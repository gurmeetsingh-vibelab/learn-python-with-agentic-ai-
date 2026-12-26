# Lesson 50 Exercise: HTTP Basics & Status Codes
# Complete each # TODO function using urllib.parse and Python stdlib only.
# Run this file until every check at the bottom prints [PASS]!

from urllib.parse import parse_qs, urlencode, urlparse, urlunparse


# --- Task 1: Build a search URL with encoded query parameters ---
def build_search_url(base_url: str, endpoint: str, params: dict[str, str]) -> str:
    """Join base_url + endpoint and encode params as a query string."""
    # TODO: Use urlparse(base_url), strip extra slashes around endpoint,
    # encode params with urlencode(params), and return urlunparse(...).
    return ""


# --- Task 2: Extract a single query parameter value ---
def get_query_param(url: str, key: str) -> str | None:
    """Return the first value for query parameter `key`, or None if missing."""
    # TODO: Parse url.query with parse_qs(...) and return values[0] if present.
    return None


# --- Task 3: Decide whether an HTTP status code should be retried ---
def should_retry_status(status_code: int) -> bool:
    """Return True only for transient retryable codes: 429, 500, 502, 503, 504."""
    # TODO: Check membership in the retryable status code set.
    return False


# --- Task 4: Build safe JSON headers with Bearer auth ---
def build_auth_headers(token: str, idempotency_key: str | None = None) -> dict[str, str]:
    """Return Content-Type, Authorization (Bearer), and optional Idempotency-Key."""
    # TODO: Validate token is non-empty (raise ValueError if blank after strip).
    # Build the headers dict and include Idempotency-Key only when provided.
    return {}


# ================= CHECKS (do not edit below) =================
print("=== Lesson 50 Exercise Checks ===")

url = build_search_url("https://api.llm.test/", "/v1/models", {"provider": "demo", "tag": "fast chat"})
if not url:
    print("[TODO] Task 1: build_search_url returned empty string.")
elif url == "https://api.llm.test/v1/models?provider=demo&tag=fast+chat":
    print("[PASS] Task 1: build_search_url encoded path and query string cleanly.")
else:
    print(f"[FAIL] Task 1: got {url!r}.")

found = get_query_param("https://api.llm.test/v1/chat?model=mini-1&region=in", "model")
missing = get_query_param("https://api.llm.test/v1/chat?model=mini-1", "version")
if found is None and missing is None:
    print("[TODO] Task 2: get_query_param returned None for existing key.")
elif found == "mini-1" and missing is None:
    print("[PASS] Task 2: get_query_param extracted 'mini-1' and returned None when missing.")
else:
    print(f"[FAIL] Task 2: found={found!r}, missing={missing!r}.")

retry_checks = {
    200: False,
    400: False,
    401: False,
    404: False,
    429: True,
    500: True,
    503: True,
}
actual_retry = {code: should_retry_status(code) for code in retry_checks}
if not any(actual_retry.values()):
    print("[TODO] Task 3: should_retry_status returned False for all codes.")
elif actual_retry == retry_checks:
    print("[PASS] Task 3: should_retry_status classified retryable vs. non-retryable codes.")
else:
    print(f"[FAIL] Task 3: got {actual_retry!r}.")

headers_plain = build_auth_headers("demo-tok-123")
headers_idem = build_auth_headers("demo-tok-123", idempotency_key="job-7")
if not headers_plain:
    print("[TODO] Task 4: build_auth_headers returned empty dict.")
elif (
    headers_plain == {
        "Content-Type": "application/json",
        "Authorization": "Bearer demo-tok-123",
    }
    and headers_idem.get("Idempotency-Key") == "job-7"
):
    try:
        build_auth_headers("   ")
        print("[FAIL] Task 4: expected ValueError for blank token.")
    except ValueError:
        print("[PASS] Task 4: build_auth_headers built valid headers and rejected blank tokens.")
else:
    print(f"[FAIL] Task 4: plain={headers_plain!r}, idem={headers_idem!r}.")
