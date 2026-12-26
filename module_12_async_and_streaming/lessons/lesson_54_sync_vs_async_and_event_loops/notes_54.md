# Lesson 54: Sync vs. Async & Event Loops

**Lesson Goal:** Understand I/O-bound vs. CPU-bound work, write `async def` coroutines, run them on an event loop with `asyncio.run()`, and see why forgetting `await` leaves work unexecuted.  
**Estimated Time:** 30–35 minutes  
**Prerequisites:** Modules 01–11 (functions, type hints, `time`, HTTP latency concepts)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **I/O-bound** | Work spent waiting on network, disk, or APIs rather than math. | Waiting for water to boil before cooking pasta. | `await asyncio.sleep(0.03)` |
| **CPU-bound** | Work spent actively crunching numbers on the processor. | Chopping onions non-stop with a knife. | `sum(i * i for i in range(10**6))` |
| **Event loop** | Single-threaded scheduler that switches between waiting tasks. | A waiter taking orders from 4 tables while kitchens cook. | `asyncio.run(main())` |
| `async def` | Declares a coroutine function whose body can pause and resume. | Writing a recipe card marked "can pause while simmering." | `async def fetch(): ...` |
| **Coroutine object** | The unstarted recipe object returned when you call `async def`. | A movie ticket you haven't scanned at the theater door. | `coro = fetch()` |
| `await` | Pauses the current coroutine until an awaitable finishes. | Stepping aside at the counter until your coffee is called. | `data = await fetch()` |
| `asyncio.run(coro)` | Creates an event loop, runs `coro` to completion, and closes the loop. | Opening the restaurant, serving the rush, locking up. | `asyncio.run(main())` |
| `asyncio.sleep(s)` | Non-blocking pause that lets other coroutines run meanwhile. | Setting a kitchen timer and prepping the next dish. | `await asyncio.sleep(0.03)` |
| `time.sleep(s)` | Blocking pause that freezes the entire thread and event loop. | Staring at the microwave door refusing to blink. | `time.sleep(0.03)` |
| `inspect.iscoroutine(x)` | Returns `True` if `x` is a coroutine object. | Checking whether a slip is a raw ticket or a plated meal. | `inspect.iscoroutine(coro)` |

---

## Part 1: Core Python — Step by Step

### 1.1 I/O-Bound vs. CPU-Bound Work
`asyncio` runs on **one thread and one CPU core**. It speeds up programs that spend most of their time *waiting* (**I/O-bound**): calling LLM APIs, querying search indexes, hitting vector databases, or reading network streams.

If your code performs heavy math (**CPU-bound**), such as training a model or hashing gigabytes of data, `asyncio` alone will not make it faster—you need multiple processes or native C extensions for that.

### 1.2 Calling an `async def` Does NOT Run It
With a normal function, `foo()` runs immediately and returns its result. With an `async def` function, calling `foo()` returns a **coroutine object** without executing a single line inside the function body:

```python
import asyncio, inspect

async def ping():
    print("running ping!")
    return "pong"

coro = ping()
print(type(coro).__name__, inspect.iscoroutine(coro))
coro.close()  # avoid RuntimeWarning when discarding an unawaited coroutine
```

**Exact output:**
```text
coroutine True
```

Notice `"running ping!"` never printed! To execute the coroutine, you must `await` it inside another `async def` function, or hand the top-level coroutine to `asyncio.run(...)`.

### 1.3 `asyncio.run()` Starts the Event Loop
Regular top-level Python code cannot use `await` directly. `asyncio.run(main())` is the bridge between synchronous script startup and asynchronous code:

```python
import asyncio

async def greet():
    await asyncio.sleep(0.01)
    return "ready"

print(asyncio.run(greet()))
```

**Exact output:**
```text
ready
```

Call `asyncio.run()` **once** at your program's entry point. Inside `async def` functions, always use `await`, never a second `asyncio.run()`.

### 1.4 `asyncio.sleep()` vs. `time.sleep()`
Both pause execution, yet they behave completely differently inside an event loop:

- `time.sleep(0.03)` freezes the entire thread. Zero other tasks can make progress.
- `await asyncio.sleep(0.03)` yields control back to the event loop so other ready tasks run during those 30 ms.

In real agent code, the same rule applies to HTTP libraries: synchronous `urllib.request` blocks the event loop just like `time.sleep()`, while async clients (`httpx.AsyncClient`, `aiohttp`) yield control just like `asyncio.sleep()`.

---

## Part 2: Agentic AI Connection

Why do sequential tool calls feel sluggish? Suppose an incident-response agent needs four independent lookups before answering:

1. `search_docs` (300 ms)
2. `fetch_status` (300 ms)
3. `query_metrics` (300 ms)
4. `check_tickets` (300 ms)

When run **synchronously**, the user stares at a spinner for `300 + 300 + 300 + 300 = 1,200 ms`. When run **concurrently on an event loop**, all four network waits overlap, so the total time drops to roughly `~300 ms`—the duration of the *single slowest tool*!

```python
import asyncio

async def lookup(name: str) -> str:
    await asyncio.sleep(0.02)
    return f"{name}:ok"

async def gather_context() -> list[str]:
    return list(await asyncio.gather(lookup("docs"), lookup("status"), lookup("metrics")))

print(asyncio.run(gather_context()))
```

**Exact output:**
```text
['docs:ok', 'status:ok', 'metrics:ok']
```

> **Rule of thumb:** Always parallelize *independent* read-only tool calls (search, metrics, tickets). Keep *dependent* steps (e.g., fetch auth token *then* query protected API) sequential with plain `await`.

---

## Part 3: Line-by-Line Walkthrough of `example_54.py`

1. **`sync_fetch_tool(...)` (lines 14–21):** Uses blocking `time.sleep(latency_s)` to mimic a traditional synchronous HTTP tool call and returns a result dict.
2. **`run_tools_sync(...)` (lines 24–29):** Loops through `tool_names` with a list comprehension, blocking for 30 ms on each tool in sequence (~120 ms total) and measuring elapsed time via `time.perf_counter()`.
3. **`async_fetch_tool(...)` (lines 32–39):** Replaces `time.sleep` with `await asyncio.sleep(latency_s)` so the event loop can schedule other tools during the wait.
4. **`run_tools_async(...)` (lines 42–48):** Passes four coroutine objects into `asyncio.gather(...)` (covered in depth in Lesson 56) so all four waits overlap in ~30 ms total.
5. **Coroutine inspection (lines 56–61):** Calls `async_fetch_tool(...)` *without* `await`, prints its type (`coroutine`) and `inspect.iscoroutine(unawaited)` (`True`), and calls `unawaited.close()` so Python exits cleanly without a `RuntimeWarning`.
6. **Comparison output (lines 64–74):** Runs both sync and async versions against the same 4 tools and prints the measured speedup ratio (`sync_ms / async_ms`) and collected observations.
7. **Entry point (lines 77–78):** `if __name__ == "__main__": asyncio.run(main())` starts and cleanly tears down the event loop.

**Verified output from `example_54.py`:**
```text
Calling async def gives: coroutine
Is coroutine object?     True

Sync sequential (4 tools): 120.6 ms
Async concurrent (4 tools): 30.7 ms
Speedup ratio: 3.93x faster

Collected observations:
  - [search_docs] search_docs result for 'API latency spike'
  - [fetch_status] fetch_status result for 'API latency spike'
  - [query_metrics] query_metrics result for 'API latency spike'
  - [check_tickets] check_tickets result for 'API latency spike'
```

*(Exact milliseconds vary slightly by machine load.)*

---

## Part 4: Common Errors & Fixes

All four outputs below were reproduced verbatim on Python 3.12.16:

### 1. Using `await` outside an `async def`
```text
  File "<string>", line 1
SyntaxError: 'await' outside function
```
**Fix:** Move the `await` inside an `async def` function and call that function with `asyncio.run(...)` at the top level.

### 2. Calling `asyncio.run()` inside an already-running event loop
```text
RuntimeError: asyncio.run() cannot be called from a running event loop
sys:1: RuntimeWarning: coroutine 'sleep' was never awaited
```
**Fix:** Inside an `async def` coroutine (or Jupyter notebook cell), use `await coro` instead of `asyncio.run(coro)`.

### 3. Awaiting a regular value (dict, list, str, or sync function result)
```text
TypeError: object dict can't be used in 'await' expression
```
**Fix:** Only `await` awaitables (coroutines, `Task`, `Future`). Call ordinary synchronous functions without `await`.

### 4. Forgetting `await` on a coroutine call
```text
<string>:4: RuntimeWarning: coroutine 'tool' was never awaited
RuntimeWarning: Enable tracemalloc to get the object allocation traceback
```
**Fix:** Add `await` before `tool()`, pass it to `asyncio.create_task()` / `asyncio.gather()`, or run it with `asyncio.run()`.

---

## Part 5: Quick Check Quiz & Mini Challenge

1. **What type does calling an `async def` function return before you `await` it?**
   <details><summary>Show Answer</summary>A <code>coroutine</code> object. The function body has not started executing yet.</details>

2. **Why does `asyncio` speed up 4 LLM API calls even though it uses only one CPU thread?**
   <details><summary>Show Answer</summary>API calls are I/O-bound: while one call waits on the network, the event loop runs the other three instead of idling.</details>

3. **What happens if you accidentally call `time.sleep(2)` inside an `async def` tool?**
   <details><summary>Show Answer</summary>It blocks the entire event loop thread for 2 seconds, stalling every other concurrent tool task.</details>

4. **How many times should you normally call `asyncio.run()` in a script?**
   <details><summary>Show Answer</summary>Once at the top-level entry point (e.g., inside <code>if __name__ == "__main__":</code>).</details>

5. **Does `asyncio` accelerate heavy CPU-bound matrix multiplication by itself?**
   <details><summary>Show Answer</summary>No. CPU-bound work never yields during computation; use multiprocessing or native libraries instead.</details>

### Mini Extension Challenge
Modify `example_54.py` to test **varying latencies** (`[0.01, 0.02, 0.05, 0.01]`). Before running, predict both `sync_ms` (sum) and `async_ms` (max), then compare against actual output.

---

## Run Commands

Run from the repository root (`learn-python-with-agentic-ai-`):

```bash
python3 module_12_async_and_streaming/lessons/lesson_54_sync_vs_async_and_event_loops/example_54.py
python3 module_12_async_and_streaming/lessons/lesson_54_sync_vs_async_and_event_loops/exercise_54.py
python3 module_12_async_and_streaming/lessons/lesson_54_sync_vs_async_and_event_loops/solution_54.py
```
