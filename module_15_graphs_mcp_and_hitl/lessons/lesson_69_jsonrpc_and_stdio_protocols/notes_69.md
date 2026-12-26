# Lesson 69: JSON-RPC 2.0 & `stdio` Protocols

**Lesson Goal:** Speak the JSON-RPC 2.0 wire protocol cleanly—building request, result, and error envelopes with standard codes (`-32700`, `-32601`, `-32602`) and newline-delimited (NDJSON) framing over `io.StringIO` / `stdio`.  
**Estimated Time:** 30–35 minutes  
**Prerequisites:** Modules 01–14 (`json.loads` / `json.dumps`, dicts, `io.StringIO`, exception handling, dispatch tables)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **JSON-RPC 2.0** | Lightweight, transport-agnostic remote procedure call format using JSON. | A standardized postal form with Sender, Request ID, Method, and Data boxes. | `{"jsonrpc": "2.0", "id": 1, "method": "ping"}` |
| `id` | Correlation token matching a response back to its exact request. | A claim ticket number at a dry cleaner. | `"id": 42` |
| `result` | Success payload field (mutually exclusive with `error`). | A stamped "APPROVED" slip with your requested info. | `{"jsonrpc": "2.0", "id": 1, "result": {"ok": True}}` |
| `error` | Failure object containing integer `code`, `message`, and optional `data`. | A rejection slip listing an official error code and reason. | `{"code": -32601, "message": "Method not found"}` |
| `-32700` | Standard **Parse error** code for invalid JSON syntax. | Receiving a letter written in unreadable smudges. | `PARSE_ERROR = -32700` |
| `-32600` | Standard **Invalid Request** code when JSON is valid but missing required envelope fields. | Mailing a readable form that forgot the Method line. | `INVALID_REQUEST = -32600` |
| `-32601` | Standard **Method not found** code for an unknown RPC method. | Ordering a dish that isn't on the menu. | `METHOD_NOT_FOUND = -32601` |
| `-32602` | Standard **Invalid params** code for missing or wrongly typed arguments. | Ordering coffee with size `"banana"`. | `INVALID_PARAMS = -32602` |
| **NDJSON framing** | One compact JSON object per line, terminated by `\n`. | Putting each letter in its own sealed envelope on a conveyor belt. | `json.dumps(msg, separators=(",", ":")) + "\n"` |
| `io.StringIO` | In-memory text stream implementing the same API as `sys.stdin` / `sys.stdout`. | A practice inbox/outbox you can inspect in unit tests. | `buf = io.StringIO()` |

---

## Part 1: Core Python — Step by Step

### 1.1 Anatomy of JSON-RPC 2.0 Envelopes
Every JSON-RPC 2.0 message is a JSON object with `"jsonrpc": "2.0"`. A **request** adds `id`, `method`, and optional `params`. A **response** echoes the exact same `id` and contains **either** `result` **or** `error`—never both.

If the server cannot even parse the incoming JSON (error `-32700`), there is no known request ID, so the response sets `"id": null`.

### 1.2 Newline-Delimited JSON (NDJSON) Framing
TCP sockets and `stdio` pipes are **byte/character streams**, not message queues—two JSON objects sent back-to-back can arrive glued together. Framing puts **exactly one JSON object per line** with compact separators (no embedded newlines!):

```python
import json, io

frame = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "ping"}, separators=(",", ":")) + "\n"
print(repr(frame))
print(json.loads(io.StringIO(frame).readline())["method"])
```

**Exact output:**
```text
'{"jsonrpc":"2.0","id":1,"method":"ping"}\n'
ping
```

Because `json.dumps` escapes any internal newline characters inside string values as `\n` (two literal characters), reading one line with `for line in in_stream:` always yields one complete message frame.

### 1.3 Standard Error Codes Save Guesswork
Instead of inventing ad-hoc strings like `"oops"` or `"bad"`, JSON-RPC 2.0 standardizes negative integer codes:

| Code | Constant | When to Return |
| :---: | :--- | :--- |
| `-32700` | `PARSE_ERROR` | Raw text is not valid JSON (`json.JSONDecodeError`). |
| `-32600` | `INVALID_REQUEST` | JSON parsed, but `"jsonrpc" != "2.0"` or `"method"` is missing/non-string. |
| `-32601` | `METHOD_NOT_FOUND` | Requested method is not in the server's handler table. |
| `-32602` | `INVALID_PARAMS` | `params` is not an object, or required arguments are missing/invalid. |

---

## Part 2: Agentic AI Connection

### 2.1 Why Agents Use JSON-RPC over `stdio` Instead of Direct Imports
When an AI agent imports tools directly as Python functions, a crashing tool, rogue dependency, or leaked secret shares the exact same process and memory as the agent brain.

Moving tools into a **separate process** speaking JSON-RPC over `stdin`/`stdout` gives you:
- **Language independence:** A Python agent can call tools written in Rust, Go, TypeScript, or Python.
- **Process isolation:** A tool server crash returns a clean error instead of taking down the orchestrator.
- **Zero-network security:** Local `stdio` pipes need no open ports, firewalls, or TLS certificates.
- **Deterministic testing:** Replace `sys.stdin`/`sys.stdout` with `io.StringIO` to test protocol handling in milliseconds.

```python
# In production stdio servers:
# NEVER use bare print("debug...") on stdout — it corrupts the NDJSON frame stream!
# Always send diagnostic logs to sys.stderr instead.
```

> **Golden rule of `stdio` servers:** `stdout` belongs exclusively to JSON-RPC protocol frames. Logs always go to `stderr` (or a file).

---

## Part 3: Line-by-Line Walkthrough of `example_69.py`

1. **Protocol Constants (lines 11–15):** Declares `JSONRPC_VERSION = "2.0"` and the four standard error codes (`-32700`, `-32600`, `-32601`, `-32602`).
2. **Envelope Builders (lines 20–48):** `make_request`, `make_result`, and `make_error` guarantee every envelope has `"jsonrpc": "2.0"` and matching `id`. `make_error` includes optional `"data"` only when provided.
3. **`encode_frame(...)` (lines 51–53):** Serializes a dict with `separators=(",", ":")` and appends `"\n"` to produce one clean NDJSON frame.
4. **`dispatch_line(...)` (lines 56–84):**
   - Ignores blank lines (`return None`).
   - Wraps `json.loads` in `try`/`except json.JSONDecodeError` → `-32700`.
   - Validates dict shape, `"jsonrpc": "2.0"`, and non-empty string `"method"` → `-32600`.
   - Validates `"params"` is a `dict` → `-32602`, and checks `handlers.get(method)` → `-32601`.
   - Runs `handler(params)` and catches `(KeyError, TypeError, ValueError)` → `-32602`.
5. **`serve_stdio(...)` (lines 87–99):** Reads any `io.TextIOBase` line-by-line, writes encoded response frames, flushes immediately (critical for interactive pipes), and returns the frame count.
6. **Demo (lines 113–135):** Feeds 5 frames (valid `ping`, valid `math/add`, missing param, unknown method, broken JSON) through `io.StringIO` and prints every response line.

**Verified output from `example_69.py`:**
```text
Processed 5 JSON-RPC frames over StringIO:
  {"jsonrpc":"2.0","id":1,"result":{"status":"pong"}}
  {"jsonrpc":"2.0","id":2,"result":{"sum":42.0}}
  {"jsonrpc":"2.0","id":3,"error":{"code":-32602,"message":"Invalid params: parameters 'a' and 'b' are required"}}
  {"jsonrpc":"2.0","id":4,"error":{"code":-32601,"message":"Method not found: unknown/op"}}
  {"jsonrpc":"2.0","id":null,"error":{"code":-32700,"message":"Parse error","data":{"detail":"Expecting property name enclosed in double quotes"}}}
```

---

## Part 4: Common Errors & Fixes

All four error lines below were reproduced verbatim on Python 3.12.16:

### 1. Parsing single-quoted or unquoted JSON keys
```text
json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
```
**Fix:** Catch `json.JSONDecodeError` and return a JSON-RPC `-32700` Parse error envelope with `"id": None`. Always produce JSON with `json.dumps(...)` instead of f-strings.

### 2. Returning a non-JSON-serializable Python object in `result`
```text
TypeError: Object of type object is not JSON serializable
```
**Fix:** Convert dataclasses (`asdict()`), dates (`.isoformat()`), UUIDs (`str()`), and custom objects to JSON primitives before calling `encode_frame(...)`.

### 3. Assuming decoded JSON is always a `dict` (e.g., receiving `[1, 2]`)
```text
AttributeError: 'list' object has no attribute 'get'
```
**Fix:** Guard with `if not isinstance(payload, dict): return make_error(None, INVALID_REQUEST, "Invalid Request")` before calling `.get(...)`.

### 4. Passing two NDJSON lines at once into `json.loads(...)`
```text
json.decoder.JSONDecodeError: Extra data: line 2 column 1 (char 8)
```
**Fix:** Iterate line-by-line (`for line in in_stream:`) and pass **one** line at a time to `json.loads(...)`.

---

## Part 5: Quick Check Quiz & Mini Challenge

1. **Why is `"id"` set to `null` (`None`) on a `-32700` Parse error?**
   <details><summary>Show Answer</summary>Because the JSON couldn't be parsed, the server never saw the caller's request <code>id</code>.</details>

2. **Can a valid JSON-RPC 2.0 response contain both `"result"` and `"error"`?**
   <details><summary>Show Answer</summary>No. Every response must contain exactly one of <code>result</code> (success) or <code>error</code> (failure).</details>

3. **Why should a `stdio` tool server never call `print("debug")` to `stdout`?**
   <details><summary>Show Answer</summary>Plain text mixed into <code>stdout</code> breaks the client's NDJSON parser with a Parse error. Write logs to <code>sys.stderr</code> instead.</details>

4. **Why call `out_stream.flush()` after writing each response frame?**
   <details><summary>Show Answer</summary>Pipes are often block-buffered; without flushing, the client can hang waiting for a response that is still sitting in Python's output buffer.</details>

5. **Which standard code means "the JSON is valid, the method exists, but a required argument is missing"?**
   <details><summary>Show Answer</summary><code>-32602</code> (Invalid params).</details>

### Mini Extension Challenge
Add support for JSON-RPC **notifications** (valid requests where `"id"` is omitted completely) in `example_69.py`: execute the handler side effect, but return `None` so **no response frame** is written back to `out_stream`.

---

## Run Commands

Run from the repository root (`learn-python-with-agentic-ai-`):

```bash
python3 module_15_graphs_mcp_and_hitl/lessons/lesson_69_jsonrpc_and_stdio_protocols/example_69.py
python3 module_15_graphs_mcp_and_hitl/lessons/lesson_69_jsonrpc_and_stdio_protocols/exercise_69.py
python3 module_15_graphs_mcp_and_hitl/lessons/lesson_69_jsonrpc_and_stdio_protocols/solution_69.py
```
