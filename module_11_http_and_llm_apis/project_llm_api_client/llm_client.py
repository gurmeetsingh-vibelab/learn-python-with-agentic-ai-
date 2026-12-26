"""Resilient LLM HTTP Client (100% Python stdlib).

Features:
- Loads API keys from environment variables (never hardcoded).
- Sends JSON POST requests with urllib.request + strict timeouts + Idempotency-Key.
- Honors Retry-After on HTTP 429 and applies jittered exponential backoff on 5xx/URLError.
- Redacts Bearer tokens, sk-* keys, and exact secret strings from logs and errors.
- Normalizes OpenAI, Gemini, and Anthropic JSON envelopes into LLMResponse dataclasses.
"""

from dataclasses import dataclass, field
import json
import logging
import os
import random
import re
import time
from typing import Callable, Literal, Protocol
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse, urlunparse
from urllib.request import Request, urlopen
import uuid

ProviderName = Literal["openai", "gemini", "anthropic"]
_BEARER_RE = re.compile(r"(Bearer\s+)([^\s\"']+)", re.IGNORECASE)
_SK_RE = re.compile(r"\b(sk-[A-Za-z0-9_-]{4,})\b")


class LLMClientError(Exception):
    """Base error raised by ResilientLLMClient with redacted message text."""

    def __init__(self, message: str, status_code: int | None = None, attempts: int = 1) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.attempts = attempts


class LLMAuthError(LLMClientError):
    """Raised on 401/403 authentication or authorization errors (non-retryable)."""


class LLMRateLimitError(LLMClientError):
    """Raised when HTTP 429 persists past max_attempts."""


class LLMTransientError(LLMClientError):
    """Raised when transient 5xx or network URLError persists past max_attempts."""


class LLMResponseError(LLMClientError):
    """Raised on non-retryable 4xx errors or malformed JSON payloads."""


@dataclass(frozen=True)
class ToolCall:
    """Normalized provider-independent tool call."""

    call_id: str
    name: str
    arguments: dict[str, object]


@dataclass(frozen=True)
class LLMResponse:
    """Normalized response returned by every provider adapter."""

    provider: ProviderName
    model: str
    text: str
    tool_calls: tuple[ToolCall, ...] = field(default_factory=tuple)
    input_tokens: int = 0
    output_tokens: int = 0
    attempts: int = 1

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


@dataclass(frozen=True)
class RetryPolicy:
    """Retry and timeout settings for outbound HTTP calls."""

    max_attempts: int = 3
    base_delay_s: float = 0.05
    max_delay_s: float = 2.0
    timeout_s: float = 5.0
    retryable_statuses: frozenset[int] = field(
        default_factory=lambda: frozenset({429, 500, 502, 503, 504})
    )


class ProviderAdapter(Protocol):
    """Structural contract for normalizing provider-specific JSON envelopes."""

    provider: ProviderName
    default_path: str

    def normalize(self, raw_payload: dict[str, object], attempts: int = 1) -> LLMResponse: ...


def _parse_json_args(raw_args: object) -> dict[str, object]:
    if isinstance(raw_args, dict):
        return dict(raw_args)
    if isinstance(raw_args, str):
        parsed = json.loads(raw_args)
        if not isinstance(parsed, dict):
            raise ValueError(f"Tool arguments must decode to dict, got {type(parsed).__name__}")
        return parsed
    raise ValueError(f"Unsupported tool arguments type: {type(raw_args).__name__}")


class OpenAIAdapter:
    provider: ProviderName = "openai"
    default_path: str = "/v1/openai/chat/completions"

    def normalize(self, raw_payload: dict[str, object], attempts: int = 1) -> LLMResponse:
        message = raw_payload["choices"][0]["message"]
        calls = tuple(
            ToolCall(
                call_id=str(item["id"]),
                name=str(item["function"]["name"]),
                arguments=_parse_json_args(item["function"].get("arguments", "{}")),
            )
            for item in message.get("tool_calls", [])
        )
        usage = raw_payload.get("usage", {})
        return LLMResponse(
            provider=self.provider,
            model=str(raw_payload.get("model", "unknown")),
            text=str(message.get("content") or ""),
            tool_calls=calls,
            input_tokens=int(usage.get("prompt_tokens", 0)),
            output_tokens=int(usage.get("completion_tokens", 0)),
            attempts=attempts,
        )


class GeminiAdapter:
    provider: ProviderName = "gemini"
    default_path: str = "/v1/gemini/generateContent"

    def normalize(self, raw_payload: dict[str, object], attempts: int = 1) -> LLMResponse:
        parts = raw_payload["candidates"][0]["content"]["parts"]
        texts: list[str] = []
        calls: list[ToolCall] = []
        for idx, part in enumerate(parts, start=1):
            if "text" in part:
                texts.append(str(part["text"]))
            elif "functionCall" in part:
                fc = part["functionCall"]
                calls.append(
                    ToolCall(
                        call_id=f"gem-{idx}",
                        name=str(fc["name"]),
                        arguments=_parse_json_args(fc.get("args", {})),
                    )
                )
        usage = raw_payload.get("usageMetadata", {})
        return LLMResponse(
            provider=self.provider,
            model=str(raw_payload.get("modelVersion", "unknown")),
            text="".join(texts),
            tool_calls=tuple(calls),
            input_tokens=int(usage.get("promptTokenCount", 0)),
            output_tokens=int(usage.get("candidatesTokenCount", 0)),
            attempts=attempts,
        )


class AnthropicAdapter:
    provider: ProviderName = "anthropic"
    default_path: str = "/v1/anthropic/messages"

    def normalize(self, raw_payload: dict[str, object], attempts: int = 1) -> LLMResponse:
        texts: list[str] = []
        calls: list[ToolCall] = []
        for block in raw_payload.get("content", []):
            if block.get("type") == "text":
                texts.append(str(block.get("text", "")))
            elif block.get("type") == "tool_use":
                calls.append(
                    ToolCall(
                        call_id=str(block["id"]),
                        name=str(block["name"]),
                        arguments=_parse_json_args(block.get("input", {})),
                    )
                )
        usage = raw_payload.get("usage", {})
        return LLMResponse(
            provider=self.provider,
            model=str(raw_payload.get("model", "unknown")),
            text="".join(texts),
            tool_calls=tuple(calls),
            input_tokens=int(usage.get("input_tokens", 0)),
            output_tokens=int(usage.get("output_tokens", 0)),
            attempts=attempts,
        )


ADAPTER_REGISTRY: dict[ProviderName, ProviderAdapter] = {
    "openai": OpenAIAdapter(),
    "gemini": GeminiAdapter(),
    "anthropic": AnthropicAdapter(),
}


def load_api_key_from_env(env_var: str = "LLM_API_KEY") -> str:
    """Load an API key from os.environ or raise RuntimeError if missing/blank."""
    value = os.environ.get(env_var, "").strip()
    if not value:
        raise RuntimeError(f"Missing or blank environment variable: {env_var!r}")
    return value


def redact_secrets(text: str, extra_secrets: tuple[str, ...] = ()) -> str:
    """Scrub Bearer tokens, sk-* keys, and explicit secrets from text."""
    cleaned = _BEARER_RE.sub(r"\1[REDACTED]", text)
    cleaned = _SK_RE.sub("[REDACTED]", cleaned)
    for secret in extra_secrets:
        if secret and len(secret) >= 4:
            cleaned = cleaned.replace(secret, "[REDACTED]")
    return cleaned


def parse_retry_after(header_value: str | None, max_delay_s: float = 2.0) -> float | None:
    """Parse numeric Retry-After header (seconds) clamped to [0, max_delay_s]."""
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
    policy: RetryPolicy,
    retry_after_header: str | None = None,
    rng: random.Random | None = None,
) -> float:
    """Honor Retry-After when valid; otherwise apply equal-jitter exponential backoff."""
    header_delay = parse_retry_after(retry_after_header, max_delay_s=policy.max_delay_s)
    if header_delay is not None:
        return header_delay
    capped = min(policy.max_delay_s, policy.base_delay_s * (2 ** max(0, attempt - 1)))
    chooser = rng if rng is not None else random
    return round(capped * 0.5 + chooser.uniform(0.0, capped * 0.5), 4)


def _join_url(base_url: str, path: str) -> str:
    parsed = urlparse(base_url)
    clean_path = f"{parsed.path.rstrip('/')}/{path.lstrip('/')}"
    return urlunparse(parsed._replace(path=clean_path))


class ResilientLLMClient:
    """Zero-dependency HTTP client for LLM APIs with retries, redaction, and adapters."""

    def __init__(
        self,
        base_url: str,
        api_key: str,
        adapter: ProviderAdapter | None = None,
        model: str = "gpt-mock-v1",
        endpoint: str | None = None,
        retry_policy: RetryPolicy | None = None,
        sleep_fn: Callable[[float], None] = time.sleep,
        rng: random.Random | None = None,
        logger: logging.Logger | None = None,
    ) -> None:
        if not api_key.strip():
            raise ValueError("api_key must not be blank")
        self.base_url = base_url
        self._api_key = api_key
        self.adapter: ProviderAdapter = adapter if adapter is not None else OpenAIAdapter()
        self.model = model
        self.endpoint = endpoint if endpoint is not None else self.adapter.default_path
        self.policy = retry_policy if retry_policy is not None else RetryPolicy()
        self._sleep_fn = sleep_fn
        self._rng = rng
        self._logger = logger if logger is not None else logging.getLogger("llm_api_client")

    def _log_event(self, level: int, event: str, **fields: object) -> None:
        payload = {"event": event, "provider": self.adapter.provider, **fields}
        safe = redact_secrets(json.dumps(payload), extra_secrets=(self._api_key,))
        self._logger.log(level, safe)

    def complete(
        self,
        prompt: str,
        idempotency_key: str | None = None,
    ) -> LLMResponse:
        """Send a prompt, retry transient failures safely, and return LLMResponse."""
        url = _join_url(self.base_url, self.endpoint)
        idem_key = idempotency_key if idempotency_key is not None else f"req-{uuid.uuid4().hex[:12]}"
        body_bytes = json.dumps({"model": self.model, "prompt": prompt}).encode("utf-8")
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Authorization": f"Bearer {self._api_key}",
            "Idempotency-Key": idem_key,
        }

        for attempt in range(1, self.policy.max_attempts + 1):
            req = Request(url=url, data=body_bytes, headers=headers, method="POST")
            try:
                with urlopen(req, timeout=self.policy.timeout_s) as resp:
                    raw_text = resp.read().decode("utf-8")
                    raw_payload = json.loads(raw_text)
                    normalized = self.adapter.normalize(raw_payload, attempts=attempt)
                    self._log_event(
                        logging.INFO,
                        "llm_request_ok",
                        attempt=attempt,
                        status=resp.status,
                        tokens=normalized.total_tokens,
                        idempotency_key=idem_key,
                    )
                    return normalized
            except HTTPError as exc:
                raw_err = exc.read().decode("utf-8", errors="replace")
                safe_err = redact_secrets(raw_err, extra_secrets=(self._api_key,))
                retry_after = exc.headers.get("Retry-After")
                self._log_event(
                    logging.WARNING,
                    "llm_http_error",
                    attempt=attempt,
                    status=exc.code,
                    error=safe_err,
                    retry_after=retry_after,
                )
                if exc.code in (401, 403):
                    raise LLMAuthError(
                        f"Auth failed (HTTP {exc.code}): {safe_err}",
                        status_code=exc.code,
                        attempts=attempt,
                    ) from None
                if exc.code in self.policy.retryable_statuses:
                    if attempt < self.policy.max_attempts:
                        delay = compute_backoff_delay(
                            attempt=attempt,
                            policy=self.policy,
                            retry_after_header=retry_after,
                            rng=self._rng,
                        )
                        self._sleep_fn(delay)
                        continue
                    if exc.code == 429:
                        raise LLMRateLimitError(
                            f"Rate limit exhausted (HTTP 429): {safe_err}",
                            status_code=429,
                            attempts=attempt,
                        ) from None
                    raise LLMTransientError(
                        f"Upstream error exhausted (HTTP {exc.code}): {safe_err}",
                        status_code=exc.code,
                        attempts=attempt,
                    ) from None
                raise LLMResponseError(
                    f"Non-retryable HTTP {exc.code}: {safe_err}",
                    status_code=exc.code,
                    attempts=attempt,
                ) from None
            except URLError as exc:
                safe_err = redact_secrets(str(exc.reason), extra_secrets=(self._api_key,))
                self._log_event(
                    logging.WARNING,
                    "llm_url_error",
                    attempt=attempt,
                    error=safe_err,
                )
                if attempt < self.policy.max_attempts:
                    delay = compute_backoff_delay(attempt=attempt, policy=self.policy, rng=self._rng)
                    self._sleep_fn(delay)
                    continue
                raise LLMTransientError(
                    f"Network error exhausted: {safe_err}",
                    status_code=None,
                    attempts=attempt,
                ) from None
            except (KeyError, IndexError, TypeError, ValueError, json.JSONDecodeError) as exc:
                safe_err = redact_secrets(str(exc), extra_secrets=(self._api_key,))
                raise LLMResponseError(
                    f"Malformed provider payload: {safe_err}",
                    status_code=None,
                    attempts=attempt,
                ) from None

        raise LLMTransientError("Retry loop exhausted unexpectedly", attempts=self.policy.max_attempts)


def main() -> None:
    try:
        from .mock_server import MockLLMServer, ScriptedResponse
    except ImportError:
        from mock_server import MockLLMServer, ScriptedResponse

    os.environ["LLM_API_KEY"] = "sk-local-test-key"
    api_key = load_api_key_from_env("LLM_API_KEY")
    sleeps: list[float] = []
    policy = RetryPolicy(max_attempts=3, base_delay_s=0.05, max_delay_s=1.0, timeout_s=3.0)

    with MockLLMServer(valid_api_keys={api_key}) as server:
        # 1. Script 429 Retry-After -> 503 -> 200 recovery
        server.state.enqueue(
            ScriptedResponse(429, {"error": "rate limit"}, {"Retry-After": "0.1"}),
            ScriptedResponse(503, {"error": "temporary outage"}),
        )
        client = ResilientLLMClient(
            base_url=server.base_url,
            api_key=api_key,
            adapter=OpenAIAdapter(),
            retry_policy=policy,
            sleep_fn=sleeps.append,
            rng=random.Random(1),
        )
        print("=== 1. Retry Recovery (429 Retry-After -> 503 -> 200) ===")
        res = client.complete("Explain idempotency")
        print(f"reply={res.text!r}, attempts={res.attempts}, tokens={res.total_tokens}, sleeps={sleeps}")

        # 2. Normalized tool calls across all 3 provider adapters
        print("\n=== 2. Normalized Tool-Call Responses (3 Providers) ===")
        for provider_name, adapter in ADAPTER_REGISTRY.items():
            provider_client = ResilientLLMClient(
                base_url=server.base_url,
                api_key=api_key,
                adapter=adapter,
                model=f"{provider_name}-mock",
                retry_policy=policy,
                sleep_fn=sleeps.append,
            )
            tool_res = provider_client.complete("tool:billing")
            print(
                f"{provider_name:<9} -> text={tool_res.text!r}, "
                f"tool_calls={tool_res.tool_calls}, tokens={tool_res.total_tokens}"
            )

        # 3. 401 failure with secret redaction
        print("\n=== 3. 401 Auth Failure & Secret Redaction ===")
        bad_key = "sk-bad-secret-value-5555"
        bad_client = ResilientLLMClient(
            base_url=server.base_url,
            api_key=bad_key,
            adapter=OpenAIAdapter(),
            retry_policy=policy,
            sleep_fn=sleeps.append,
        )
        try:
            bad_client.complete("Should fail immediately")
        except LLMAuthError as exc:
            print(f"caught={type(exc).__name__}, attempts={exc.attempts}, msg={exc}")
            print(f"secret_leaked={bad_key in str(exc)}")


if __name__ == "__main__":
    main()
