# Lesson 51: JSON APIs with `urllib.request` & Local Mock Servers

**Lesson Goal:** Send real HTTP `GET`/`POST` JSON requests using only Python's standard library (`urllib.request`, `urllib.error`), handle `HTTPError` before `URLError`, and run 100% offline tests against a local `http.server.HTTPServer` bound to `127.0.0.1` port `0`.  
**Estimated Time:** 30 minutes  
**Prerequisites:** Modules 01–10 & Lesson 50 (HTTP methods, headers, status codes, `json`, `try`/`except`, context managers)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| `urllib.request.Request` | Object holding URL, HTTP method, headers, and encoded bytes body. | A sealed envelope ready to drop in the mailbox. | `Request(url, data=body, method="POST")` |
| `urlopen(req, timeout=...)` | Opens the HTTP connection, sends the request, and returns a response stream. | Mailing the envelope and waiting up to N seconds for a reply. | `with urlopen(req, timeout=5.0) as resp:` |
| **UTF-8 bytes** | Raw bytes sent over TCP sockets (`str.encode("utf-8")` / `bytes.decode("utf-8")`). | Translating a handwritten note into radio dots and back. | `json.dumps(payload).encode("utf-8")` |
| `HTTPError` | Raised by `urlopen` for non-2xx HTTP status codes (`400`, `401`, `404`, `429`, `500`). | The post office delivered it, and the recipient stamped `REFUSED`. | `except HTTPError as exc: code = exc.code` |
| `URLError` | Raised when no HTTP response arrives at all (refused connection, DNS, timeout). | Nobody answered the door or the road was closed. | `except URLError as exc: msg = exc.reason` |
| `HTTPServer` | Built-in single-process HTTP server for local testing and mocks. | Setting up a cardboard rehearsal storefront in your living room. | `HTTPServer(("127.0.0.1", 0), Handler)` |
| **Ephemeral port (`0`)** | Asking the OS to pick any currently free local port automatically. | Taking the next open parking spot instead of fighting over #8000. | `port = server.server_address[1]` |
| **Daemon thread** | Background thread (`daemon=True`) that will not trap Python open on exit. | A rehearsal helper who leaves automatically when the show ends. | `threading.Thread(..., daemon=True)` |

---

## Part 1: Core Python — Step by Step

### 1.1 Encoding & Decoding UTF-8 JSON Payloads
HTTP sockets only transmit **`bytes`**, never Python `dict` or `str` objects. Encode going out and decode coming back:

```python
import json

payload = {"prompt": "Hello"}
outgoing_bytes = json.dumps(payload).encode("utf-8")
print(type(outgoing_bytes), outgoing_bytes)

incoming_dict = json.loads(outgoing_bytes.decode("utf-8"))
print(type(incoming_dict), incoming_dict)
```

Output:
```text
<class 'bytes'> b'{"prompt": "Hello"}'
<class 'dict'> {'prompt': 'Hello'}
```

### 1.2 Building a `Request` and Using `with urlopen(...)`
Always wrap `urlopen` in a `with` statement so sockets close immediately even if parsing raises an error, and always pass `timeout=`:

```python
from urllib.request import Request, urlopen

req = Request(
    url=f"{base_url}/v1/chat",
    data=json.dumps({"prompt": "hi"}).encode("utf-8"),
    headers={"Content-Type": "application/json", "Accept": "application/json"},
    method="POST",
)
with urlopen(req, timeout=5.0) as resp:
    data = json.loads(resp.read().decode("utf-8"))
```

### 1.3 Catch `HTTPError` **Before** `URLError`
In Python's exception hierarchy, **`HTTPError` is a subclass of `URLError`**! If you put `except URLError:` first, it swallows `HTTPError` and you lose `.code` and the JSON error body:

```python
try:
    with urlopen(req, timeout=5.0) as resp:
        ...
except HTTPError as exc:
    # Server DID reply with 4xx/5xx — inspect exc.code and exc.read()
    body = exc.read().decode("utf-8", errors="replace")
except URLError as exc:
    # No HTTP response arrived (connection refused, DNS failure, timeout)
    reason = str(exc.reason)
```

### 1.4 Spinning Up a Clean Local Mock Server
Bind to **`127.0.0.1`** (loopback only — never exposed externally) and port **`0`** (no "address already in use" collisions). Always clean up in `finally`:

```python
server = HTTPServer(("127.0.0.1", 0), LocalLLMHandler)
port = server.server_address[1]
thread = threading.Thread(target=server.serve_forever, daemon=True)
thread.start()
try:
    yield f"http://127.0.0.1:{port}"
finally:
    server.shutdown()
    server.server_close()
    thread.join(timeout=2.0)
```

---

## Part 2: Agentic AI Connection

Testing an agent's HTTP layer against a real cloud API is slow, costs money, and cannot reliably reproduce edge cases like `400`, `404`, or dropped sockets. With a 50-line `HTTPServer` mock:

- Your code exercises **real TCP sockets, real UTF-8 JSON encoding, real HTTP headers, and real `urlopen` timeouts**.
- Your tests run in milliseconds, **100% offline with zero API keys**.
- When it is time to connect a live LLM provider, you only swap `base_url` and add your real API key from `os.environ`!

Example live responses from the local mock server:
```text
{'ok': True, 'status': 200, 'data': {'model': 'local-mock-v1', 'reply': 'Mock answer for: Summarize HTTP status 429', 'usage': {'total_tokens': 8}}}
{'ok': False, 'status': 400, 'error': {'error': 'Missing required field: prompt'}}
{'ok': False, 'status': 404, 'error': {'error': 'Unknown GET path: /missing'}}
```

---

## Part 3: Line-by-Line Walkthrough of `example_51.py`

1. **`LocalLLMHandler._send_json()` (lines 20–26):** Encodes a dict to UTF-8 JSON bytes, writes `Content-Type` and exact `Content-Length`, and sends the body.
2. **`do_GET()` (lines 28–32):** Serves `200 {"status": "ok"}` on `/health`, otherwise `404`.
3. **`do_POST()` (lines 34–59):** Reads `Content-Length` bytes from `self.rfile`, decodes UTF-8 JSON, rejects invalid JSON or blank `prompt` with `400`, and returns a mock completion with `usage.total_tokens`.
4. **`log_message()` (lines 61–63):** Silences `BaseHTTPRequestHandler`'s default stderr logs so script output stays readable.
5. **`run_mock_server()` (lines 66–77):** `@contextmanager` binding `("127.0.0.1", 0)`, starting `serve_forever` on a daemon thread, yielding the ephemeral URL, and calling `shutdown()` + `server_close()` + `join()` inside `finally`.
6. **`request_json()` (lines 80–106):** Encodes optional `payload`, builds `Request`, opens with `timeout=timeout_s`, and returns uniform `{ok, status, data}` or `{ok, status, error}` dicts while catching `HTTPError` before `URLError`.
7. **`main()` (lines 109–130):** Exercises `GET /health`, `POST /v1/chat` (`200`), blank prompt (`400`), unknown route (`404`), and then calls `/health` *after* exiting the `with` block to trigger a real `URLError`!

### Exact Output of `example_51.py`

```text
Started local mock server at http://127.0.0.1:37009

=== 1. GET /health ===
{'ok': True, 'status': 200, 'data': {'status': 'ok', 'mode': 'offline-mock'}}

=== 2. POST /v1/chat (200 OK) ===
{'ok': True, 'status': 200, 'data': {'model': 'local-mock-v1', 'reply': 'Mock answer for: Summarize HTTP status 429', 'usage': {'total_tokens': 8}}}

=== 3. POST /v1/chat (400 Bad Request -> HTTPError) ===
{'ok': False, 'status': 400, 'error': {'error': 'Missing required field: prompt'}}

=== 4. GET /missing (404 Not Found -> HTTPError) ===
{'ok': False, 'status': 404, 'error': {'error': 'Unknown GET path: /missing'}}

=== 5. After server shutdown (URLError) ===
ok=False, status=None, error_present=True
```

*(Note: your ephemeral port number like `37009` will differ on each run.)*

---

## Part 4: Common Errors & Fixes (Verbatim Python 3.12 Output)

### 1. Passing `str` instead of `bytes` to `Request(data=...)` -> `TypeError`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/urllib/request.py", line 215, in urlopen
    return opener.open(url, data, timeout)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/urllib/request.py", line 512, in open
    req = meth(req)
          ^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/urllib/request.py", line 1288, in do_request_
    raise TypeError(msg)
TypeError: POST data should be bytes, an iterable of bytes, or a file object. It cannot be of type str.
```
**Fix:** Always encode JSON text with `.encode("utf-8")` before passing it as `data=`.

### 2. Parsing truncated or non-JSON response text -> `JSONDecodeError`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/json/__init__.py", line 346, in loads
    return _default_decoder.decode(s)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/json/decoder.py", line 338, in decode
    obj, end = self.raw_decode(s, idx=_w(s, 0).end())
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/json/decoder.py", line 354, in raw_decode
    obj, end = self.scan_once(s, idx)
               ^^^^^^^^^^^^^^^^^^^^^^
json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
```
**Fix:** Wrap `json.loads()` in `try`/`except json.JSONDecodeError` and fall back to the raw text string (especially on error pages!).

### 3. Connecting to a stopped server or closed port -> `URLError`
```text
urllib.error.URLError: <urlopen error [Errno 111] Connection refused>
```
**Fix:** Catch `URLError` (after `HTTPError`) and return a structured error dict or retry within bounds.

### 4. Passing a non-serializable object to `json.dumps()` -> `TypeError`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/json/__init__.py", line 231, in dumps
    return _default_encoder.encode(obj)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/json/encoder.py", line 200, in encode
    chunks = self.iterencode(o, _one_shot=True)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/json/encoder.py", line 258, in iterencode
    return _iterencode(o, 0)
           ^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/json/encoder.py", line 180, in default
    raise TypeError(f'Object of type {o.__class__.__name__} '
TypeError: Object of type object is not JSON serializable
```
**Fix:** Convert custom objects (e.g., dataclasses via `asdict()`) into plain dicts/lists/primitives before calling `json.dumps()`.

---

## Part 5: Quick Check Quiz

1. Why must `except HTTPError:` appear **before** `except URLError:`?
2. Why do we bind local test servers to `("127.0.0.1", 0)` instead of `("0.0.0.0", 8080)`?
3. What type must `Request(data=...)` receive for a JSON `POST` body?
4. Why do we call `server.server_close()` **after** `server.shutdown()` in a `finally` block?
5. What header tells `BaseHTTPRequestHandler` how many bytes to read from `self.rfile`?

<details>
<summary><b>Click to reveal answers</b></summary>

1. Because `HTTPError` inherits from `URLError`; reversing them causes `URLError` to swallow HTTP errors and hide `.code` and the error body.
2. `127.0.0.1` restricts traffic to your own machine, and port `0` asks the OS for any free ephemeral port so tests never collide.
3. `bytes` (produced by `json.dumps(payload).encode("utf-8")`).
4. `shutdown()` stops the `serve_forever()` loop, and `server_close()` releases the underlying OS socket cleanly—even if an exception occurs mid-test.
5. `Content-Length`.

</details>

### Mini Extension Challenge
Add a `GET /v1/models` route to `LocalLLMHandler` in `example_51.py` returning `{"models": ["local-mock-v1", "local-fast-v1"]}` and assert `request_json(f"{base_url}/v1/models")["ok"] is True`.

---

## Run Commands

```bash
python3 module_11_http_and_llm_apis/lessons/lesson_51_json_apis_and_urllib/example_51.py
python3 module_11_http_and_llm_apis/lessons/lesson_51_json_apis_and_urllib/exercise_51.py
python3 module_11_http_and_llm_apis/lessons/lesson_51_json_apis_and_urllib/solution_51.py
```
