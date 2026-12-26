"""Lesson 50 Example: HTTP Basics & Status Codes.

Demonstrates building and inspecting URLs/query strings with urllib.parse,
constructing LLM REST request specs (method, URL, headers, timeout),
and classifying HTTP status codes for idempotent vs. non-idempotent retries.
Runs 100% offline with zero network calls.
"""

from dataclasses import dataclass
from typing import Literal
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

HttpMethod = Literal["GET", "POST", "PUT", "DELETE"]
StatusAction = Literal["ok", "retry", "auth_error", "client_error", "server_error"]


@dataclass(frozen=True)
class HttpRequestSpec:
    """Plain blueprint describing an outbound HTTP request."""

    method: HttpMethod
    url: str
    headers: dict[str, str]
    timeout_s: float
    idempotency_key: str | None = None


STATUS_INFO: dict[int, tuple[str, StatusAction, bool]] = {
    200: ("OK", "ok", False),
    400: ("Bad Request", "client_error", False),
    401: ("Unauthorized", "auth_error", False),
    403: ("Forbidden", "auth_error", False),
    404: ("Not Found", "client_error", False),
    429: ("Too Many Requests", "retry", True),
    500: ("Internal Server Error", "server_error", True),
    503: ("Service Unavailable", "retry", True),
}


def build_url(base_url: str, path: str, query: dict[str, str] | None = None) -> str:
    """Safely join a base URL, path, and URL-encoded query parameters."""
    parsed = urlparse(base_url)
    clean_path = f"{parsed.path.rstrip('/')}/{path.lstrip('/')}"
    encoded_query = urlencode(query) if query else ""
    return urlunparse(parsed._replace(path=clean_path, query=encoded_query))


def inspect_url(url: str) -> dict[str, object]:
    """Break a URL into its structural components and decoded query dict."""
    parts = urlparse(url)
    return {
        "scheme": parts.scheme,
        "host": parts.netloc,
        "path": parts.path,
        "query": parse_qs(parts.query),
    }


def is_idempotent(method: HttpMethod, has_idempotency_key: bool = False) -> bool:
    """Return True if repeating the request is safe without duplicate side effects."""
    if method in ("GET", "PUT", "DELETE"):
        return True
    return has_idempotency_key


def classify_status(status_code: int) -> dict[str, object]:
    """Classify an HTTP status code into an agent retry decision."""
    if status_code in STATUS_INFO:
        reason, action, retryable = STATUS_INFO[status_code]
    elif 200 <= status_code < 300:
        reason, action, retryable = ("Success", "ok", False)
    elif 400 <= status_code < 500:
        reason, action, retryable = ("Client Error", "client_error", False)
    elif 500 <= status_code < 600:
        reason, action, retryable = ("Server Error", "server_error", True)
    else:
        reason, action, retryable = ("Unexpected Status", "client_error", False)
    return {
        "status": status_code,
        "reason": reason,
        "action": action,
        "retryable": retryable,
    }


def build_llm_request_spec(
    base_url: str,
    model: str,
    api_key_preview: str,
    timeout_s: float = 15.0,
    idempotency_key: str | None = None,
) -> HttpRequestSpec:
    """Build a standard LLM chat-completions POST request specification."""
    if timeout_s <= 0:
        raise ValueError("timeout_s must be greater than 0")
    url = build_url(base_url, "/v1/chat/completions", {"model": model})
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Authorization": f"Bearer {api_key_preview}",
    }
    if idempotency_key is not None:
        headers["Idempotency-Key"] = idempotency_key
    return HttpRequestSpec(
        method="POST",
        url=url,
        headers=headers,
        timeout_s=timeout_s,
        idempotency_key=idempotency_key,
    )


def main() -> None:
    print("=== 1. Building & Inspecting an LLM API URL ===")
    spec = build_llm_request_spec(
        base_url="https://api.example-llm.test",
        model="gpt-mini-v1",
        api_key_preview="<from-env>",
        timeout_s=10.0,
        idempotency_key="req-0042",
    )
    print(f"Method:  {spec.method}")
    print(f"URL:     {spec.url}")
    print(f"Timeout: {spec.timeout_s}s")
    print(f"Parsed:  {inspect_url(spec.url)}")
    print("Headers:")
    for name, value in spec.headers.items():
        print(f"  {name}: {value}")

    print("\n=== 2. Idempotency Check ===")
    print(f"GET  (no key):       idempotent={is_idempotent('GET')}")
    print(f"POST (no key):       idempotent={is_idempotent('POST')}")
    print(f"POST (with key):     idempotent={is_idempotent('POST', has_idempotency_key=True)}")

    print("\n=== 3. Status Code Classification ===")
    for code in (200, 400, 401, 403, 404, 429, 500, 503):
        info = classify_status(code)
        print(
            f"HTTP {info['status']} ({info['reason']:<21}) -> "
            f"action={info['action']:<12} retryable={info['retryable']}"
        )


if __name__ == "__main__":
    main()
