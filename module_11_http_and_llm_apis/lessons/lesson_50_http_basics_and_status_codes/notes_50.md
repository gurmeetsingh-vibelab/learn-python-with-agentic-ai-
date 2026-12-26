# Lesson 50: HTTP Basics & Status Codes

**Lesson Goal:** Understand the exact anatomy of an HTTP request and response (URLs, query strings, methods, headers, status codes, timeouts, and idempotency) and classify every LLM REST API status code into a safe agent decision.  
**Estimated Time:** 25–30 minutes  
**Prerequisites:** Modules 01–10 (dictionaries, functions, JSON, exceptions, dataclasses, `Literal` type hints)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **HTTP** | The request/response text protocol browsers and AI clients use to talk to servers. | Sending a postcard with an address and receiving a stamped reply card. | `GET /health` -> `200 OK` |
| **URL** | Full address pointing to a server and resource (`scheme://host/path?query`). | Building street address + apartment number + delivery note. | `https://api.llm.test/v1/chat?model=mini` |
| `urllib.parse.urlparse` | Splits a URL string into `scheme`, `netloc`, `path`, `params`, `query`, `fragment`. | Separating an envelope into city, street, and zip code. | `urlparse("https://a.test/v1?x=1").path` |
| `urllib.parse.urlencode` | Safely turns a dict into an escaped `key=value&...` query string. | Replacing spaces with `+` so a form stays readable. | `urlencode({"tag": "fast chat"})` |
| `urllib.parse.parse_qs` | Decodes a query string into a `dict[str, list[str]]`. | Turning form fields back into a checklist. | `parse_qs("model=mini-1")` |
| **Method (`GET`/`POST`)** | Verb saying what you want: `GET` reads data, `POST` sends data to create/compute. | Asking to *read* a menu (`GET`) vs. *placing* an order (`POST`). | `method="POST"` |
| **Header** | Key-value metadata attached to a request or response (format, auth, keys). | Labels stuck on the outside of a package (`FRAGILE`, `PAID`). | `{"Authorization": "Bearer ..."}` |
| **Status Code** | 3-digit integer summarizing how the server handled the request. | A stamp saying `APPROVED`, `TRY LATER`, or `BAD FORM`. | `200`, `401`, `429`, `503` |
| **Timeout** | Maximum seconds a client will wait before giving up on a silent server. | Hanging up if nobody answers after 10 rings. | `timeout_s=10.0` |
| **Idempotency** | Repeating the same request produces the same result with no duplicate side effects. | Pressing an elevator button twice calls the elevator once. | `headers["Idempotency-Key"] = "req-42"` |

---

## Part 1: Core Python — Step by Step

### 1.1 Parsing & Building URLs with `urllib.parse`
Never glue query strings together with raw f-strings when values might contain spaces, `&`, or `?`. Use `urllib.parse`:

```python
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

base = urlparse("https://api.llm.test/")
clean_url = urlunparse(base._replace(path="/v1/models", query=urlencode({"tag": "fast chat"})))
print(clean_url)
print(parse_qs(urlparse(clean_url).query))
```

Output:
```text
https://api.llm.test/v1/models?tag=fast+chat
{'tag': ['fast chat']}
```

Notice `parse_qs` always maps each key to a **list** of strings because HTTP allows repeated parameters like `?tag=a&tag=b`.

### 1.2 HTTP Methods: `GET` vs. `POST`
- **`GET`** fetches information (e.g., `/health`, `/v1/models`). It carries **no request body** and is **idempotent** by definition.
- **`POST`** submits a payload (e.g., prompts and tool schemas to `/v1/chat/completions`). It is **not** idempotent by default unless the server accepts an `Idempotency-Key` header.
- Other common verbs: **`PUT`** (replace resource, idempotent) and **`DELETE`** (remove resource, idempotent).

### 1.3 Essential Headers for JSON APIs
Every REST API client routinely sends three headers:
- `Content-Type: application/json` — tells the server what format your request body is in.
- `Accept: application/json` — tells the server what format you want back.
- `Authorization: Bearer <token>` — proves who you are (always loaded from `os.environ`, never hardcoded).
- `Idempotency-Key: <unique-id>` — optional safety header letting servers deduplicate safe retries of `POST` calls.

### 1.4 The 8 Status Codes Every Developer Memorizes

| Code | Name | Meaning | Retry? |
| :---: | :--- | :--- | :---: |
| **`200`** | OK | Request succeeded and response body is ready. | No |
| **`400`** | Bad Request | Your JSON or parameters are invalid. Fix code before resending. | No |
| **`401`** | Unauthorized | Missing or invalid API key / token. | No |
| **`403`** | Forbidden | Key is valid, but lacks permission for this model or route. | No |
| **`404`** | Not Found | Wrong URL path or unknown model name. | No |
| **`429`** | Too Many Requests | Rate limit hit. Wait (`Retry-After` or backoff), then retry. | **Yes** |
| **`500`** | Internal Server Error | Server crashed unexpectedly. Retry with bounded backoff. | **Yes** |
| **`503`** | Service Unavailable | Server temporarily overloaded or restarting. Retry with backoff. | **Yes** |

### 1.5 Why Timeouts Are Non-Negotiable
Without a timeout, a stalled TCP connection can freeze an agent worker **forever**. Always require `timeout_s > 0` (for example `10.0`–`30.0` seconds for LLM requests) so stuck calls fail cleanly and trigger fallback logic.

---

## Part 2: Agentic AI Connection

Every cloud LLM call—whether OpenAI, Gemini, or Anthropic—is just an HTTP `POST` request with a JSON body and an HTTP response with a status code and JSON body:

```text
POST https://api.example-llm.test/v1/chat/completions?model=gpt-mini-v1
Content-Type: application/json
Accept: application/json
Authorization: Bearer <from-env>
Idempotency-Key: req-0042

{"model": "gpt-mini-v1", "messages": [{"role": "user", "content": "Summarize ticket 42"}]}
```

Your agent's retry policy maps directly onto HTTP status classes:
- **`2xx`:** Parse the JSON envelope and continue the ReAct loop.
- **`400` / `404`:** Bug in your request builder or tool schema — fail fast and log!
- **`401` / `403`:** Credential or RBAC problem — fail fast, redact secrets, alert operator!
- **`429` / `500` / `503`:** Transient condition — retry only within `max_attempts`, ideally with an `Idempotency-Key` so a timed-out `POST` does not trigger duplicate tool side effects.

Example idempotency decision output:
```text
GET  (no key):       idempotent=True
POST (no key):       idempotent=False
POST (with key):     idempotent=True
```

---

## Part 3: Line-by-Line Walkthrough of `example_50.py`

1. **Lines 13–14:** Type aliases `HttpMethod` and `StatusAction` use `Literal[...]` to constrain allowed strings cleanly.
2. **Lines 17–25:** `@dataclass(frozen=True) class HttpRequestSpec` models an immutable outbound request blueprint (`method`, `url`, `headers`, `timeout_s`, `idempotency_key`).
3. **Lines 28–37:** `STATUS_INFO` lookup table maps the 8 core status codes to `(reason, action, retryable)` tuples.
4. **Lines 40–45:** `build_url()` uses `urlparse`, strips duplicate slashes around the path, encodes `query` with `urlencode`, and reassembles with `urlunparse`.
5. **Lines 48–56:** `inspect_url()` breaks a URL back into `scheme`, `host`, `path`, and decoded `query` dictionary.
6. **Lines 59–63:** `is_idempotent()` returns `True` for `GET`/`PUT`/`DELETE`, and for `POST` only when `has_idempotency_key=True`.
7. **Lines 66–81:** `classify_status()` looks up exact codes in `STATUS_INFO` and falls back to status ranges (`2xx`, `4xx`, `5xx`).
8. **Lines 84–106:** `build_llm_request_spec()` rejects `timeout_s <= 0` with `ValueError`, builds headers including `Bearer` auth and optional `Idempotency-Key`, and returns an `HttpRequestSpec`.
9. **Lines 109–139:** `main()` prints the full request blueprint, idempotency table, and status classification matrix.

### Exact Output of `example_50.py`

```text
=== 1. Building & Inspecting an LLM API URL ===
Method:  POST
URL:     https://api.example-llm.test/v1/chat/completions?model=gpt-mini-v1
Timeout: 10.0s
Parsed:  {'scheme': 'https', 'host': 'api.example-llm.test', 'path': '/v1/chat/completions', 'query': {'model': ['gpt-mini-v1']}}
Headers:
  Content-Type: application/json
  Accept: application/json
  Authorization: Bearer <from-env>
  Idempotency-Key: req-0042

=== 2. Idempotency Check ===
GET  (no key):       idempotent=True
POST (no key):       idempotent=False
POST (with key):     idempotent=True

=== 3. Status Code Classification ===
HTTP 200 (OK                   ) -> action=ok           retryable=False
HTTP 400 (Bad Request          ) -> action=client_error retryable=False
HTTP 401 (Unauthorized         ) -> action=auth_error   retryable=False
HTTP 403 (Forbidden            ) -> action=auth_error   retryable=False
HTTP 404 (Not Found            ) -> action=client_error retryable=False
HTTP 429 (Too Many Requests    ) -> action=retry        retryable=True
HTTP 500 (Internal Server Error) -> action=server_error retryable=True
HTTP 503 (Service Unavailable  ) -> action=retry        retryable=True
```

---

## Part 4: Common Errors & Fixes (Verbatim Python 3.12 Output)

### 1. Passing a string instead of a dict to `urlencode()` -> `TypeError`
```text
Traceback (most recent call last):
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/urllib/parse.py", line 1004, in urlencode
    raise TypeError
TypeError

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/urllib/parse.py", line 1010, in urlencode
    raise TypeError("not a valid non-string sequence "
TypeError: not a valid non-string sequence or mapping object
```
**Fix:** Pass a dict or list of 2-tuples: `urlencode({"model": "mini"})`.

### 2. Negative timeout value -> `ValueError`
```text
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/socket.py", line 847, in create_connection
    sock.settimeout(timeout)
ValueError: Timeout value out of range
```
**Fix:** Validate `timeout_s > 0` up front (as `build_llm_request_spec` does).

### 3. Passing fewer than 6 components to `urlunparse()` -> `ValueError`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/urllib/parse.py", line 530, in urlunparse
    scheme, netloc, url, params, query, fragment, _coerce_result = (
    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
ValueError: not enough values to unpack (expected 7, got 4)
```
**Fix:** Pass a 6-tuple `(scheme, netloc, path, params, query, fragment)` or use `parsed._replace(...)`.

### 4. Calling `.get()` directly on `urlparse()` result -> `AttributeError`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
AttributeError: 'ParseResult' object has no attribute 'get'
```
**Fix:** Call `parse_qs(urlparse(url).query).get("x")` instead.

---

## Part 5: Quick Check Quiz

1. Why does `parse_qs("model=mini-1")` return `{"model": ["mini-1"]}` instead of `{"model": "mini-1"}`?
2. Which three status codes from this lesson are typically retryable?
3. Why should you **never** retry HTTP `401` or `400` in a loop?
4. What makes `POST` unsafe to retry blindly, and what header helps make retries safe?
5. What happens in production if you forget to pass `timeout=...` to an HTTP client?

<details>
<summary><b>Click to reveal answers</b></summary>

1. Because a URL query string may legally repeat the same key multiple times (`?tag=a&tag=b`), so `parse_qs` always returns lists.
2. `429` (Too Many Requests), `500` (Internal Server Error), and `503` (Service Unavailable).
3. Neither is transient: `400` means your payload is invalid and `401` means your API key is missing or wrong—retrying sends the exact same broken request.
4. Repeating a `POST` can create duplicate records, charges, or tool actions; an `Idempotency-Key` header lets the server recognize and deduplicate retries.
5. The request can hang indefinitely if a server accepts the connection and never replies, freezing your agent worker.

</details>

### Mini Extension Challenge
Add `502` (`Bad Gateway`, retryable) and `504` (`Gateway Timeout`, retryable) to `STATUS_INFO` in `example_50.py`, and add a helper `is_safe_to_retry(spec, status_code)` that only returns `True` when both `is_idempotent(...)` and `classify_status(...)["retryable"]` are `True`.

---

## Run Commands

```bash
python3 module_11_http_and_llm_apis/lessons/lesson_50_http_basics_and_status_codes/example_50.py
python3 module_11_http_and_llm_apis/lessons/lesson_50_http_basics_and_status_codes/exercise_50.py
python3 module_11_http_and_llm_apis/lessons/lesson_50_http_basics_and_status_codes/solution_50.py
```
