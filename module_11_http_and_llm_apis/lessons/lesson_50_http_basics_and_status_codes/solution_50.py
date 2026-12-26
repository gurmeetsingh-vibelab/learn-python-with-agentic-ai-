# Lesson 50 Solution: HTTP Basics & Status Codes
# Reference solution using urllib.parse and Python stdlib only.

from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


# --- Task 1: Build a search URL with encoded query parameters ---
def build_search_url(base_url: str, endpoint: str, params: dict[str, str]) -> str:
    """Join base_url + endpoint and encode params as a query string."""
    parsed = urlparse(base_url)
    clean_path = f"{parsed.path.rstrip('/')}/{endpoint.lstrip('/')}"
    query = urlencode(params) if params else ""
    return urlunparse(parsed._replace(path=clean_path, query=query))


# --- Task 2: Extract a single query parameter value ---
def get_query_param(url: str, key: str) -> str | None:
    """Return the first value for query parameter `key`, or None if missing."""
    values = parse_qs(urlparse(url).query).get(key)
    return values[0] if values else None


# --- Task 3: Decide whether an HTTP status code should be retried ---
def should_retry_status(status_code: int) -> bool:
    """Return True only for transient retryable codes: 429, 500, 502, 503, 504."""
    return status_code in RETRYABLE_STATUS_CODES


# --- Task 4: Build safe JSON headers with Bearer auth ---
def build_auth_headers(token: str, idempotency_key: str | None = None) -> dict[str, str]:
    """Return Content-Type, Authorization (Bearer), and optional Idempotency-Key."""
    clean_token = token.strip()
    if not clean_token:
        raise ValueError("Authorization token must not be blank")
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {clean_token}",
    }
    if idempotency_key is not None:
        headers["Idempotency-Key"] = idempotency_key
    return headers


# ================= CHECKS =================
print("=== Lesson 50 Solution Checks ===")

url = build_search_url("https://api.llm.test/", "/v1/models", {"provider": "demo", "tag": "fast chat"})
if url == "https://api.llm.test/v1/models?provider=demo&tag=fast+chat":
    print("[PASS] Task 1: build_search_url encoded path and query string cleanly.")
else:
    print(f"[FAIL] Task 1: got {url!r}.")

found = get_query_param("https://api.llm.test/v1/chat?model=mini-1&region=in", "model")
missing = get_query_param("https://api.llm.test/v1/chat?model=mini-1", "version")
if found == "mini-1" and missing is None:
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
if actual_retry == retry_checks:
    print("[PASS] Task 3: should_retry_status classified retryable vs. non-retryable codes.")
else:
    print(f"[FAIL] Task 3: got {actual_retry!r}.")

headers_plain = build_auth_headers("demo-tok-123")
headers_idem = build_auth_headers("demo-tok-123", idempotency_key="job-7")
if (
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
