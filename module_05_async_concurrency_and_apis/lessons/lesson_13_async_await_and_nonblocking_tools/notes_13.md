# Lesson 13: `async`/`await`, Event Loops & Non-Blocking Tools

---

## Glossary: Key Terms Used in This Lesson (With Explanations & Examples)

| Term | Plain-English Explanation | Concrete Example |
| :--- | :--- | :--- |
| **`async def`** | Declares a **coroutine function**—a function that can pause at `await` points instead of blocking the entire Python thread. | `async def greet(name: str) -> str:` |
| **`await`** | Pauses *only* the current coroutine while waiting for an async operation (like network I/O or a sleep timer), letting other ready tasks run on the same thread. | `await asyncio.sleep(0.08)` |
| **Coroutine / Coroutine Object** | The unstarted "work ticket" returned when you call an `async def` function without `await`. Nothing inside it runs until you `await` it or pass it to the event loop. | `coro = greet_after_delay("Asha", 0.02)` |
| **Event Loop** | Python's single-threaded traffic controller inside `asyncio` that keeps a queue of paused/ready coroutines and switches to whichever one can make progress next. | Started automatically by `asyncio.run(main())` |
| **`asyncio.run()`** | The bridge from normal (synchronous) Python into `asyncio`: it creates a fresh event loop, runs the top-level coroutine to completion, and closes the loop. | `if __name__ == "__main__": asyncio.run(main())` |
| **`asyncio.sleep(delay)`** | Non-blocking timer that pauses the current coroutine for `delay` seconds while letting other tasks run—unlike `time.sleep()`, which freezes everything. | `await asyncio.sleep(0.03)` |
| **`asyncio.gather()`** | Schedules multiple coroutines concurrently on the event loop, waits for all of them to finish, and returns their results in the **exact input order**. | `await asyncio.gather(task_a(), task_b())` |
| **`*` Unpacking in `gather`** | The star operator expands a list or generator of coroutines into separate positional arguments (`gather(c1, c2, c3)` instead of `gather([c1, c2, c3])`). | `await asyncio.gather(*(fn(s) for s in items))` |
| **Generator Expression** | A lazy, memory-light expression inside `(...)` that produces one item at a time instead of building an intermediate list first. | `(async_lookup_service(s) for s in services)` |
| **`time.perf_counter()`** | High-resolution monotonic clock ideal for measuring short elapsed durations—never jumps backward if the system clock adjusts. | `start = time.perf_counter(); ...; elapsed = time.perf_counter() - start` |
| **Cooperative Concurrency** | Tasks voluntarily yield control at `await` points so multiple I/O waits overlap on **one** CPU thread without thread-locking bugs. | 3 × `0.08s` network waits finishing in `~0.08s` |
| **Type Hints (`-> str`, `-> None`, `list[str]`)** | Annotations documenting what types parameters accept and what a function returns (`-> None` means it prints/acts without returning a value). | `async def gather_service_statuses(services: list[str]) -> list[str]:` |
| **Default Parameter Value** | A fallback value (`param: type = default`) used when the caller omits that argument, while still letting callers override it by position or keyword. | `delay: float = 0.03` |
| **F-String Precision (`:.3f`)** | Format rule inside `{expr:.3f}` that renders a floating-point number with exactly 3 digits after the decimal point. | `f"took {elapsed:.3f}s"` → `"took 0.081s"` |

---

## Part 1: Core Python — Every Concept & Syntax Used in Lesson 13

### 1.1 Blocking (Synchronous) vs. Non-Blocking (Asynchronous) Execution
Imagine a chef making soup and toast:
- **Synchronous (blocking):** Put soup on the stove -> stand staring at the pot for 10 minutes -> *only then* put bread in the toaster (total: **12 minutes**).
- **Asynchronous (cooperative concurrency):** Put soup on the stove -> while waiting for it to simmer, put bread in the toaster -> serve both together (total: **10 minutes**).

Python's `asyncio` works the exact same way for **I/O-bound work** (HTTP API calls, database queries, LLM requests, disk reads). While one task is waiting on bytes over the network, Python's **event loop** switches to another ready task on the same thread.

*(Important boundary: `asyncio` speeds up **waiting** on I/O. For heavy CPU math like training a neural network or resizing 1,000 images, Python uses `multiprocessing` or C extensions, because CPU math never pauses at `await`.)*

### 1.2 Coroutine Functions (`async def`), Coroutine Objects, `await`, and `asyncio.run`
Putting `async` before `def` turns a regular function into a **coroutine function**:

```python
import asyncio

async def fetch_data(label: str, delay: float = 0.05) -> str:
    print(f"Start {label}")
    await asyncio.sleep(delay)   # Voluntarily yields control while waiting
    print(f"Done  {label}")
    return f"{label}:ok"

# Calling fetch_data("A") does NOT execute its body—it returns a coroutine object!
# Start the event loop from normal Python using asyncio.run():
async def demo() -> None:
    result = await fetch_data("A", delay=0.02)  # Keyword arg overrides default 0.05
    print(result)                               # Output: A:ok

asyncio.run(demo())
```

Key mechanics:
1. Calling `fetch_data("A")` creates a `<coroutine object>`—nothing prints yet.
2. `await` can **only** appear inside an `async def` function. It runs the coroutine to completion (pausing whenever it hits `await asyncio.sleep(...)` or network I/O) and evaluates to its return value (`"A:ok"`).
3. `asyncio.run(...)` is called **once** at the synchronous boundary (typically under `if __name__ == "__main__":`) to create an event loop, execute `main()`, and tear the loop down cleanly.

### 1.3 Sequential `await` vs. Concurrent `asyncio.gather()`
Even inside an `async def` function, writing two `await` statements one after another still runs them **one at a time**:

```python
# SEQUENTIAL (slow: 0.10s + 0.10s = ~0.20s):
r1 = await fetch_data("A", 0.10)
r2 = await fetch_data("B", 0.10)

# CONCURRENT (fast: both timers overlap -> ~0.10s total!):
results = await asyncio.gather(
    fetch_data("A", 0.10),
    fetch_data("B", 0.10),
)
# results is ["A:ok", "B:ok"]
```

How `asyncio.gather(*coros)` works:
- It wraps every passed coroutine into a scheduled task on the event loop **immediately**, before awaiting any of them.
- It waits until **all** tasks complete.
- It returns results in the **exact order you passed the coroutines**, even if `"B"` finishes earlier than `"A"`.

### 1.4 Dynamic Fan-Out with `*` Unpacking and Generator Expressions
When you have a dynamic list like `services = ["auth", "billing", "orders", "search"]`, you cannot hardcode four separate `gather(...)` arguments. Instead, combine a **generator expression** with **`*` argument unpacking**:

```python
services = ["auth", "billing", "orders", "search"]

# WRONG: passes ONE generator object instead of 4 separate coroutines -> TypeError!
# results = await asyncio.gather((fetch_data(s) for s in services))

# RIGHT: `*` unpacks the generator into 4 positional arguments to gather(...)
results = await asyncio.gather(*(fetch_data(s) for s in services))
print(list(results))  # Convert to a concrete list[str]
```

Here, `(fetch_data(s) for s in services)` produces the 4 coroutine objects lazily, and `*` hands them to `asyncio.gather` as `gather(coro_0, coro_1, coro_2, coro_3)`.

### 1.5 Benchmarking Concurrency with `time.perf_counter()` and `:.3f`
To prove that tasks actually overlapped instead of running sequentially, measure wall-clock elapsed time:

```python
import time

start = time.perf_counter()
# ... await concurrent work ...
elapsed = time.perf_counter() - start
print(f"Completed in {elapsed:.3f}s")   # e.g., "Completed in 0.081s"
```

Why `time.perf_counter()` instead of `time.time()`? `time.time()` returns wall-clock calendar time and can jump backward during NTP clock syncs. `time.perf_counter()` is a high-resolution monotonic timer built specifically for measuring code duration.

### 1.6 Guarding Script Entry Points (`if __name__ == "__main__":`)
Every Python file has a built-in `__name__` variable:
- When executed directly (`python example_13.py`), `__name__ == "__main__"` is `True`, so `asyncio.run(main())` runs.
- When imported by another module or test runner (`import example_13`), `__name__` is the module name, so importing helper functions does **not** accidentally launch an event loop.

---

## Part 2: Agentic AI Concepts Explained Simply

### 2.1 Parallel Tool Fan-Out
Before generating an answer, an enterprise incident or research agent often needs 3–6 independent pieces of context:
- Fetch error logs from Datadog/Splunk (`0.3s`)
- Check recent GitHub deployments (`0.3s`)
- Query Prometheus/PagerDuty alerts (`0.3s`)
- Look up customer SLA tier in CRM (`0.3s`)

If the agent calls those tools **sequentially**, every reasoning turn stalls for `0.3s × 4 = 1.2s+` just waiting on network sockets. With **parallel tool fan-out** (`asyncio.gather`), the agent dispatches all 4 tool requests at the same instant and receives every observation in `~0.3s`—cutting I/O latency by **75%** while keeping the list of observations in deterministic order for the LLM prompt.

### 2.2 Why Modern Agent Frameworks Are `async`-Native
Frameworks like **LangGraph**, **FastAPI**, **PydanticAI**, **OpenAI / Gemini async clients**, and the **MCP Python SDK** are built around `async def` and `asyncio` event loops so a single backend server can orchestrate hundreds of concurrent user sessions and parallel tool calls without spawning heavy OS threads for every waiting HTTP socket.

*(Preview of Lesson 14: `asyncio.gather` fires every coroutine at once. When fanning out 50+ calls, Lesson 14 adds `asyncio.Semaphore` and `asyncio.TaskGroup` so you don't overwhelm downstream APIs with `429 Too Many Requests` errors.)*

---

## Part 3: Line-by-Line Walkthrough of `example_13.py`

Open [example_13.py](example_13.py) and trace how each line runs:

1. **Imports (Lines 13–14):**
   - `import asyncio` brings in the event loop, `sleep`, `gather`, and `run`.
   - `import time` provides `time.perf_counter()` for measuring wall-clock duration.
2. **Simple Greeting Coroutine (`greet_after_delay`, Lines 17–22):**
   - Takes `name: str` and `delay: float`, returning `str`.
   - `await asyncio.sleep(delay)` yields control to the event loop for `delay` seconds, then returns `f"Hello, {name}!"`.
3. **Simulated Diagnostic Tools (Lines 25–40):**
   - `fetch_logs_async`, `fetch_deploys_async`, and `fetch_alerts_async` each simulate an `0.08s` non-blocking API call and return a tagged observation string.
4. **Part A — Basic `await` and `asyncio.gather` (`main`, Lines 43–61):**
   - Line 51: `single = await greet_after_delay("Asha", 0.02)` pauses `main()` for `0.02s` and stores `"Hello, Asha!"`.
   - Lines 57–60: `await asyncio.gather(...)` schedules `"Task-1"` and `"Task-2"` (`0.03s` each) together, finishing in `~0.03s` and returning `["Hello, Task-1!", "Hello, Task-2!"]`.
5. **Part B — Parallel Agent Tool Fan-Out (Lines 66–83):**
   - Line 69: Captures `start = time.perf_counter()`.
   - Lines 73–77: `await asyncio.gather(...)` fires logs, deploys, and alerts calls for `"checkout-api"` simultaneously.
   - Line 78: `elapsed = time.perf_counter() - start` measures total wall-clock time (`~0.08s` instead of `3 × 0.08s = 0.24s`).
   - Lines 80–83: Prints each observation and formats `elapsed` to 3 decimal places with `{elapsed:.3f}s`.
6. **Entry Point (Lines 88–89):**
   - `if __name__ == "__main__": asyncio.run(main())` boots the event loop, runs `main()`, and exits cleanly.

---

## Part 4: Step-by-Step Guide for `exercise_13.py`

Open [exercise_13.py](exercise_13.py). Your task is to replace the two `raise NotImplementedError(...)` placeholders while keeping all function signatures and `run_checks()` intact:

1. **`async_lookup_service(service_name: str, delay: float = 0.03) -> str` (Lines 18–36):**
   - Call `await asyncio.sleep(delay)` so the event loop stays non-blocking.
   - Return `f"{service_name}:healthy"`.
   - Note that `delay` defaults to `0.03` when omitted, or uses whatever value a caller passes (e.g. `delay=0.01` on line 65).

2. **`gather_service_statuses(services: list[str]) -> list[str]` (Lines 39–59):**
   - Build a generator expression creating one coroutine per service: `(async_lookup_service(s) for s in services)`.
   - Unpack those coroutines into `asyncio.gather` using `*`:
     ```python
     results = await asyncio.gather(*(async_lookup_service(s) for s in services))
     return list(results)
     ```
   - `run_checks()` (lines 62–77) calls your functions with `["auth", "billing", "orders", "search"]` (4 × `0.03s`) and asserts both exact output order and `elapsed < 0.10` seconds—proving true concurrent overlap!

Run both scripts from the repository root:
```bash
python module_05_async_concurrency_and_apis/lessons/lesson_13_async_await_and_nonblocking_tools/example_13.py
python module_05_async_concurrency_and_apis/lessons/lesson_13_async_await_and_nonblocking_tools/exercise_13.py
```

---

## Common Pitfalls

1. **Calling `time.sleep(1)` inside an `async def` function:** `time.sleep()` blocks the entire OS thread and freezes the event loop—zero other tasks can progress! Always use `await asyncio.sleep(...)`.
2. **Forgetting `await` before calling an `async def` function:** Writing `res = async_lookup_service("auth")` sets `res` to an unexecuted `<coroutine object>` instead of `"auth:healthy"`, and Python emits a `RuntimeWarning: coroutine '...' was never awaited`.
3. **Forgetting `*` when passing a list or generator to `asyncio.gather()`:** `asyncio.gather([c1, c2])` raises `TypeError: unhashable type` / `An asyncio.Future, a coroutine or an awaitable is required` because `gather` expects separate positional arguments (`*(...)`).
4. **Calling `asyncio.run()` inside an already-running `async def` function:** Calling `asyncio.run()` while an event loop is active raises `RuntimeError: asyncio.run() cannot be called from a running event loop`. Use `asyncio.run()` once at the top level and `await` everywhere inside.

### Quick Check Questions
1. Why is `await asyncio.sleep(0.1)` fundamentally different from `time.sleep(0.1)`? *(Answer: `await asyncio.sleep` yields control back to the event loop so other coroutines can run during the wait; `time.sleep` blocks the entire thread.)*
2. What happens if you call `greet_after_delay("Asha", 0.02)` without `await`? *(Answer: It creates and returns an unexecuted coroutine object instead of running the function body.)*
3. Why does `gather_service_statuses` need `*` in `asyncio.gather(*(async_lookup_service(s) for s in services))`? *(Answer: `asyncio.gather` accepts separate coroutine arguments `*coros`, so `*` unpacks the generator expression into individual positional arguments.)*
4. What does `asyncio.gather(coro_a, coro_b)` guarantee about the order of returned results? *(Answer: Results are returned in the exact input order `[result_a, result_b]`, even if `coro_b` finishes before `coro_a`.)*
5. When does `asyncio` NOT make a program faster? *(Answer: Pure CPU-bound computation with no I/O waiting, because CPU work does not yield at `await` points.)*
