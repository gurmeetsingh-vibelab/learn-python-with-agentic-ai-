"""Lesson 52 Example: Rate Limits, Exponential Backoff & Secret Hygiene.

Demonstrates loading API keys from os.environ (never hardcoded), redacting
secrets in logs and error strings, parsing Retry-After headers on HTTP 429,
and computing jittered exponential backoff with random.uniform.
Runs 100% offline against a local HTTPServer on 127.0.0.1 port 0.
"""

from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
import random
import re
import threading
import time
from typing import Callable, Iterator
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

RETRYABLE_CODES = {429, 500, 502, 503, 504}
_BEARER_RE = re.compile(r"(Bearer\s+)([^\s\"']+)", re.IGNORECASE)
_KEY_PREFIX_RE = re.compile(r"\b(sk-[A-Za-z0-9_-]{4,})\b")


def load_api_key(env_var: str = "DEMO_LLM_API_KEY") -> str:
    """Read an API key from os.environ and fail clearly if missing or blank."""
    value = os.environ.get(env_var, "").strip()
    if not value:
        raise RuntimeError(
            f"Missing environment variable {env_var!r}. Set it before calling the LLM API."
        )
    return value


def redact_secrets(text: str, extra_secrets: tuple[str, ...] = ()) -> str:
    """Scrub Bearer tokens, sk-* keys, and explicit secret values from logs/errors."""
    redacted = _BEARER_RE.sub(r"\1[REDACTED]", text)
    redacted = _KEY_PREFIX_RE.sub("[REDACTED]", redacted)
    for secret in extra_secrets:
        if secret and len(secret) >= 4:
            redacted = redacted.replace(secret, "[REDACTED]")
    return redacted


def parse_retry_after(header_value: str | None, max_delay_s: float = 5.0) -> float | None:
    """Parse a numeric Retry-After header (seconds) and clamp it to [0, max_delay_s]."""
    if header_value is None:
        return None
    try:
        seconds = float(header_value.strip())
    except ValueError:
        return None
    if seconds < 0:
        return None
    return min(seconds, max_delay_s)


def compute_backoff_delay(
    attempt: int,
    base_delay_s: float = 0.05,
    max_delay_s: float = 1.0,
    retry_after_header: str | None = None,
    rng: random.Random | None = None,
) -> float:
    """Honor Retry-After when valid; otherwise use exponential backoff with jitter."""
    server_delay = parse_retry_after(retry_after_header, max_delay_s=max_delay_s)
    if server_delay is not None:
        return server_delay
    capped_exp = min(max_delay_s, base_delay_s * (2 ** max(0, attempt - 1)))
    chooser = rng if rng is not None else random
    # Equal-jitter formula: half fixed + half random spread to avoid thundering herds.
    return round(capped_exp * 0.5 + chooser.uniform(0.0, capped_exp * 0.5), 4)


def post_with_retry(
    url: str,
    payload: dict[str, object],
    api_key: str,
    max_attempts: int = 3,
    timeout_s: float = 3.0,
    sleep_fn: Callable[[float], None] = time.sleep,
    rng: random.Random | None = None,
) -> dict[str, object]:
    """POST JSON with Bearer auth, Retry-After backoff, and secret redaction."""
    body = json.dumps(payload).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }
    history: list[str] = []

    for attempt in range(1, max_attempts + 1):
        req = Request(url=url, data=body, headers=headers, method="POST")
        try:
            with urlopen(req, timeout=timeout_s) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return {"ok": True, "attempts": attempt, "data": data, "history": history}
        except HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="replace")
            safe_err = redact_secrets(err_body, extra_secrets=(api_key,))
            if exc.code in RETRYABLE_CODES and attempt < max_attempts:
                delay = compute_backoff_delay(
                    attempt=attempt,
                    retry_after_header=exc.headers.get("Retry-After"),
                    rng=rng,
                )
                history.append(f"attempt {attempt}: HTTP {exc.code} -> sleep {delay:.3f}s")
                sleep_fn(delay)
                continue
            return {
                "ok": False,
                "attempts": attempt,
                "status": exc.code,
                "error": safe_err,
                "history": history,
            }
        except URLError as exc:
            safe_err = redact_secrets(str(exc.reason), extra_secrets=(api_key,))
            if attempt < max_attempts:
                delay = compute_backoff_delay(attempt=attempt, rng=rng)
                history.append(f"attempt {attempt}: URLError -> sleep {delay:.3f}s")
                sleep_fn(delay)
                continue
            return {
                "ok": False,
                "attempts": attempt,
                "status": None,
                "error": safe_err,
                "history": history,
            }

    return {"ok": False, "attempts": max_attempts, "status": None, "error": "exhausted", "history": history}


class FlakyRateLimitHandler(BaseHTTPRequestHandler):
    """Returns 429 Retry-After, then 503, then 200; /auth-error echoes secret in error."""

    attempts = 0

    def _send(self, code: int, body: dict[str, object], extra_headers: dict[str, str] | None = None) -> None:
        raw = json.dumps(body).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(raw)

    def do_POST(self) -> None:
        _ = self.rfile.read(int(self.headers.get("Content-Length", "0")))
        if self.path == "/auth-error":
            auth = self.headers.get("Authorization", "")
            self._send(401, {"error": f"Invalid credentials: {auth}"})
            return

        FlakyRateLimitHandler.attempts += 1
        n = FlakyRateLimitHandler.attempts
        if n == 1:
            self._send(429, {"error": "rate limit exceeded"}, {"Retry-After": "0.02"})
        elif n == 2:
            self._send(503, {"error": "upstream overloaded"})
        else:
            self._send(200, {"reply": "Recovered after rate limit and 503!"})

    def log_message(self, format: str, *args: object) -> None:
        pass


@contextmanager
def run_flaky_server() -> Iterator[str]:
    """Launch FlakyRateLimitHandler on 127.0.0.1 ephemeral port 0."""
    FlakyRateLimitHandler.attempts = 0
    server = HTTPServer(("127.0.0.1", 0), FlakyRateLimitHandler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2.0)


def main() -> None:
    os.environ["DEMO_LLM_API_KEY"] = "sk-demo-fake-key-9876"
    api_key = load_api_key("DEMO_LLM_API_KEY")
    recorded_sleeps: list[float] = []
    deterministic_rng = random.Random(42)

    print("=== 1. Secret Redaction Check ===")
    sample_log = f"Request failed with header Authorization: Bearer {api_key}"
    print(redact_secrets(sample_log, extra_secrets=(api_key,)))

    with run_flaky_server() as base_url:
        print("\n=== 2. Retry Recovery (429 Retry-After -> 503 -> 200) ===")
        result = post_with_retry(
            url=f"{base_url}/v1/chat",
            payload={"prompt": "hi"},
            api_key=api_key,
            max_attempts=3,
            sleep_fn=recorded_sleeps.append,
            rng=deterministic_rng,
        )
        print(f"ok={result['ok']}, attempts={result['attempts']}, data={result['data']}")
        for entry in result["history"]:
            print(f"  {entry}")

        print("\n=== 3. Non-Retryable 401 with Redacted Secret ===")
        auth_fail = post_with_retry(
            url=f"{base_url}/auth-error",
            payload={"prompt": "hi"},
            api_key=api_key,
            max_attempts=3,
            sleep_fn=recorded_sleeps.append,
            rng=deterministic_rng,
        )
        print(
            f"ok={auth_fail['ok']}, status={auth_fail['status']}, "
            f"attempts={auth_fail['attempts']}, error={auth_fail['error']}"
        )
        print(f"Secret leaked? {api_key in str(auth_fail['error'])}")


if __name__ == "__main__":
    main()
