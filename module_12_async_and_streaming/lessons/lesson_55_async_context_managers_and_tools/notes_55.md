# Lesson 55: Async Context Managers & Non-Blocking Tools

**Lesson Goal:** Build safe, leak-free async tool clients using `__aenter__`, `__aexit__`, `async with`, and `@asynccontextmanager` so connections always close—even when tools raise exceptions.  
**Estimated Time:** 25–30 minutes  
**Prerequisites:** Modules 01–11 (`with`, classes, generators, `try`/`finally`) & Lesson 54 (`async def`, `await`)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **Async context manager** | An object that runs async setup on enter and async cleanup on exit. | A lab room that unlocks asynchronously and auto-locks on exit. | `async with client as c:` |
| `async with` | Enters an async context manager and guarantees `__aexit__` runs. | Borrowing a library book with an automatic return chute. | `async with db_pool() as db:` |
| `__aenter__(self)` | Coroutine method executed when entering `async with`. | Checking in and getting your badge activated. | `async def __aenter__(self):` |
| `__aexit__(self, ...)` | Coroutine method executed on exit, whether clean or via exception. | Turning off lights and locking the door even after a fire alarm. | `async def __aexit__(self, et, e, tb):` |
| `@asynccontextmanager` | Decorator turning an `async def` generator into an async context manager. | A lightweight wrapper around setup / `yield` / `finally` teardown. | `@asynccontextmanager` |
| **Resource leak** | Leaving HTTP pools, sockets, or DB connections open after an error. | Leaving the faucet running every time you drop a glass. | Missing `await session.close()` |
| **Exception suppression** | Returning `True` from `__aexit__` hides an exception (usually unsafe). | Hiding a smoke alarm under a pillow instead of fixing the fire. | `return False  # propagate error` |
| **Multiple contexts** | Entering several async clients cleanly in a single `async with` header. | Checking out both a laptop and a lab key at one desk. | `async with A() as a, B() as b:` |

---

## Part 1: Core Python — Step by Step

### 1.1 Why Regular `with` Cannot Do Async Cleanup
In Lesson 35 you used `with open(...) as f:` so Python always closed files. Network tool clients (HTTP connection pools, database sessions, MCP stdio transports) need to **`await`** during open and close so cleanup doesn't block the event loop. Regular `__enter__` / `__exit__` cannot use `await`, which is why Python provides `__aenter__` / `__aexit__` and `async with`.

### 1.2 Class-Based Async Context Manager
Implement both coroutine methods on your tool client class:

```python
class AsyncDB:
    async def __aenter__(self):
        self.open = True
        return self

    async def __aexit__(self, exc_type, exc, tb):
        self.open = False
        return False  # never swallow errors silently
```

When Python leaves the `async with` block—whether normally, via `return`, or via an exception—it **always** awaits `__aexit__(exc_type, exc, tb)`.
- On a clean exit, `exc_type`, `exc`, and `tb` are all `None`.
- On an error, `exc_type` is the exception class (e.g., `ConnectionError`).
- Returning `False` (or `None`) lets the exception propagate normally to the caller.

### 1.3 Concise Helper with `@asynccontextmanager`
When you don't need a full class, `contextlib.asynccontextmanager` lets you write setup, `yield`, and cleanup in one short function:

```python
from contextlib import asynccontextmanager

@asynccontextmanager
async def open_client(name: str):
    resource = {"name": name, "open": True}
    try:
        yield resource
    finally:
        resource["open"] = False
```

> **Critical rule:** Always wrap `yield` in `try: ... finally: ...`! Without `finally`, an exception inside the caller's `async with` block skips the cleanup lines after `yield`.

---

## Part 2: Agentic AI Connection

Production agents open many short-lived and pooled async I/O clients:
- **Search tools** (async web search or vector DB sessions)
- **Database tools** (async SQL connection pools)
- **HTTP/LLM clients** (e.g., `async with httpx.AsyncClient() as client:`)

An agent loop that catches tool failures *without* `async with` slowly leaks open sockets until the container crashes with `Too many open files`. Wrapping every async tool session in `async with` guarantees deterministic teardown:

```python
import asyncio
from contextlib import asynccontextmanager

@asynccontextmanager
async def tool_session(name: str):
    print(f"open:{name}")
    try:
        yield f"client:{name}"
    finally:
        print(f"close:{name}")

async def main():
    async with tool_session("search") as s:
        print("using", s)

asyncio.run(main())
```

**Exact output:**
```text
open:search
using client:search
close:search
```

Notice how multiple clients exit in **reverse (LIFO)** order—just like stacked `with` blocks—so inner dependent clients close before outer shared sessions.

---

## Part 3: Line-by-Line Walkthrough of `example_55.py`

1. **`AsyncToolSession.__init__` (lines 18–22):** Initializes `service_name`, simulated `latency_s`, `is_open = False`, and `calls = 0`.
2. **`AsyncToolSession.__aenter__` (lines 24–28):** Simulates async handshake (`await asyncio.sleep`), marks `is_open = True`, logs `[OPEN]`, and returns `self` so `as db` binds the instance.
3. **`AsyncToolSession.__aexit__` (lines 30–41):** Marks `is_open = False`, logs `[CLOSE]` with call count and exit status (`clean` or `error:ConnectionError`), and returns `False` so exceptions propagate.
4. **`AsyncToolSession.query` (lines 43–48):** Guards against calling a closed session by raising `RuntimeError`, simulates non-blocking I/O, increments `calls`, and returns a result string.
5. **`open_search_tool` (lines 51–62):** Uses `@asynccontextmanager` with `try` / `yield client` / `finally` so `client["open"] = False` runs on every exit path.
6. **Happy path (lines 66–73):** Opens both `vector_db` and `runbooks` in one `async with` statement, confirming `runbooks` closes *before* `vector_db`.
7. **Error path (lines 75–81):** Raises `ConnectionError("upstream reset")` inside the block, proves `[CLOSE] ... status=error:ConnectionError` ran before the `except` handler caught the error, and confirms `http.is_open` is `False`.

**Verified output from `example_55.py`:**
```text
--- 1. Happy path with nested async with ---
[OPEN]  session=vector_db
[OPEN]  search_index=runbooks
DB response: vector_db:top_k=3
Search hits: 3
[CLOSE] search_index=runbooks hits=3
[CLOSE] session=vector_db calls=1 status=clean
After exit -> db.is_open=False, idx['open']=False

--- 2. Guaranteed cleanup when tool raises ---
[OPEN]  session=http_api
http_api:/health
[CLOSE] session=http_api calls=1 status=error:ConnectionError
Caught outside block: upstream reset (http.is_open=False)
```

---

## Part 4: Common Errors & Fixes

All four outputs below were reproduced verbatim on Python 3.12.16:

### 1. Using `async with` on a synchronous context manager
```text
TypeError: 'S' object does not support the asynchronous context manager protocol
```
**Fix:** Use plain `with` for sync objects (like `open()`), or implement `__aenter__`/`__aexit__` for async clients.

### 2. Using plain `with` on an async context manager
```text
TypeError: 'A' object does not support the context manager protocol
```
**Fix:** Replace `with` with `async with` inside an `async def` function.

### 3. Using `async with` outside an `async def`
```text
  File "<string>", line 1
SyntaxError: 'async with' outside async function
```
**Fix:** Move the `async with` block inside an `async def` function and execute it via `asyncio.run(...)`.

### 4. `@asynccontextmanager` function that never hits `yield`
```text
RuntimeError: generator didn't yield
```
**Fix:** Ensure every code path through an `@asynccontextmanager` function reaches `yield resource` exactly once (and wrap it in `try`/`finally`).

---

## Part 5: Quick Check Quiz & Mini Challenge

1. **Which two special methods make a class usable with `async with`?**
   <details><summary>Show Answer</summary><code>async def __aenter__(self)</code> and <code>async def __aexit__(self, exc_type, exc, tb)</code>.</details>

2. **Why should `__aexit__` normally return `False`?**
   <details><summary>Show Answer</summary>Returning <code>True</code> silently swallows any exception raised inside the <code>async with</code> block. Returning <code>False</code> ensures errors remain visible while cleanup still runs.</details>

3. **In `async with A() as a, B() as b:`, which resource closes first?**
   <details><summary>Show Answer</summary><code>B</code> closes first, then <code>A</code> (LIFO order).</details>

4. **In `@asynccontextmanager`, what happens if you omit `try: ... finally: ...` around `yield` and the caller raises `ValueError`?**
   <details><summary>Show Answer</summary>The exception is thrown at the <code>yield</code> line, skipping every cleanup statement after <code>yield</code> and leaking the resource.</details>

### Mini Extension Challenge
Add a `max_calls` limit to `AsyncToolSession` in `example_55.py` that raises `RuntimeError("rate limit exceeded")` on the 3rd query, and verify `__aexit__` still closes the session and logs `status=error:RuntimeError`.

---

## Run Commands

Run from the repository root (`learn-python-with-agentic-ai-`):

```bash
python3 module_12_async_and_streaming/lessons/lesson_55_async_context_managers_and_tools/example_55.py
python3 module_12_async_and_streaming/lessons/lesson_55_async_context_managers_and_tools/exercise_55.py
python3 module_12_async_and_streaming/lessons/lesson_55_async_context_managers_and_tools/solution_55.py
```
