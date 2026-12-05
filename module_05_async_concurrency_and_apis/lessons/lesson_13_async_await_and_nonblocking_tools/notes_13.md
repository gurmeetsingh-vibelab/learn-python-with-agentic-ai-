# Lesson 13: `async`/`await`, Event Loops & Non-Blocking Tools

---

## Glossary: Key Terms Used in This Lesson (With Explanations & Examples)

| Term | Plain-English Explanation | Concrete Example |
| :--- | :--- | :--- |
| **`async def`** | Declares a **coroutine function**—a special function that can pause at `await` points instead of blocking the entire Python thread. | `async def greet(name: str) -> str:` |
| **`await`** | Pauses *only* the current coroutine while waiting for an async operation (like network I/O or a sleep timer), letting other ready tasks run on the same thread. | `await asyncio.sleep(0.08)` |
| **Coroutine / Coroutine Object** | The unstarted "work ticket" returned when you call an `async def` function without `await`. Nothing inside it runs until you `await` it or hand it to the event loop. | `coro = greet_after_delay("Asha", 0.02)` |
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
| **`if __name__ == "__main__":`** | Python's script-entry guard—runs the indented block only when the file is executed directly, not when imported by tests or other modules. | `if __name__ == "__main__": asyncio.run(main())` |

---

## Part 1: Core Python — Every Concept & Syntax Used in Lesson 13

### 1.1 Blocking (Synchronous) vs. Non-Blocking (Asynchronous) Execution
Imagine a chef making soup and toast in a kitchen with one stove:
- **Synchronous (blocking):** Put soup on the stove → stand staring at the pot for 10 minutes without moving → *only then* put bread in the toaster for 2 minutes (total: **12 minutes**).
- **Asynchronous (cooperative concurrency):** Put soup on the stove → while waiting for it to simmer, put bread in the toaster → serve both when ready (total: **10 minutes**).

Python's `asyncio` works the exact same way for **I/O-bound work** (HTTP API calls, database queries, LLM requests, disk reads). Most of the time an agent spends calling an API is *waiting* for bytes to travel across the network. While one task is waiting on a network socket, Python's **event loop** switches to another ready task on the **same** CPU thread.

> **Important boundary:** `asyncio` speeds up **waiting** on I/O. For heavy CPU math (like training a neural network or resizing 1,000 images), Python uses `multiprocessing` or C extensions, because pure CPU math never pauses at `await`.

### 1.2 Coroutine Functions (`async def`), Coroutine Objects, `await`, and `asyncio.run`
Putting `async` before `def` turns a normal Python function into a **coroutine function**—a function capable of pausing mid-execution and resuming later:

```python
import asyncio

async def fetch_data(label: str, delay: float = 0.05) -> str:
    print(f"Start {label}")
    await asyncio.sleep(delay)   # Voluntarily yields control while waiting
    print(f"Done  {label}")
    return f"{label}:ok"

async def demo() -> None:
    # Calling fetch_data("A") does NOT run its body yet—it returns a coroutine object!
    # Adding `await` hands it to the event loop and waits for its return value.
    result = await fetch_data("A", delay=0.02)  # Keyword arg overrides default 0.05
    print(result)                               # Output: A:ok

# Bridge from normal (synchronous) Python into the async event loop:
if __name__ == "__main__":
    asyncio.run(demo())
```

Let's unpack every single piece of syntax here:
1. **`async def fetch_data(label: str, delay: float = 0.05) -> str:`**
   - `async def` tells Python this function can contain `await` expressions.
   - `label: str` and `delay: float = 0.05` are **type hints** with a **default parameter value** (`0.05`). If a caller writes `await fetch_data("A")`, `delay` automatically becomes `0.05`. If they pass `delay=0.02`, it overrides the default.
   - `-> str` documents that awaiting this coroutine produces a `str` (`-> None` on `demo` means it returns nothing).
2. **Coroutine Object:** If you call `fetch_data("A")` *without* `await`, Python does **not** run `print("Start A")`. Instead, it hands back an unstarted `<coroutine object fetch_data>`—like an unredeemed work ticket.
3. **`await`:** Can **only** be used inside an `async def` function. `await asyncio.sleep(delay)` tells the event loop: *"Pause just this coroutine for `delay` seconds, run any other ready coroutines in the meantime, and wake me up when the timer finishes."*
4. **`asyncio.run(demo())`:** Called **once** at the synchronous entry point (inside `if __name__ == "__main__":`). It creates a brand-new event loop, runs `demo()` until completion, and closes the loop cleanly.

### 1.3 Sequential `await` vs. Concurrent `asyncio.gather()`
A common beginner surprise: simply putting `async`/`await` on your functions does **not** automatically make them run in parallel! Writing two `await` statements one after another still runs them **one at a time**:

```python
# SEQUENTIAL (slow: 0.10s + 0.10s = ~0.20s):
r1 = await fetch_data("A", 0.10)   # Waits full 0.10s before line 2 even starts!
r2 = await fetch_data("B", 0.10)

# CONCURRENT (fast: both timers overlap -> ~0.10s total!):
results = await asyncio.gather(
    fetch_data("A", 0.10),
    fetch_data("B", 0.10),
)
# results is ["A:ok", "B:ok"]
```

How `asyncio.gather(*coros)` works under the hood:
- It wraps every passed coroutine into a scheduled task on the event loop **immediately**, before awaiting any of them.
- It waits until **all** tasks finish.
- It returns their results in the **exact order you passed the coroutines**, even if `"B"` finishes earlier than `"A"`.

### 1.4 Dynamic Fan-Out with `*` Unpacking and Generator Expressions
When you have a dynamic list like `services = ["auth", "billing", "orders", "search"]`, you cannot hardcode four separate arguments to `gather(...)`. Instead, combine a **generator expression** with **`*` argument unpacking**:

```python
services = ["auth", "billing", "orders", "search"]

# WRONG: passes ONE generator object instead of 4 separate coroutines -> TypeError!
# results = await asyncio.gather((fetch_data(s) for s in services))

# RIGHT: `*` unpacks the generator into 4 positional arguments to gather(...)
results = await asyncio.gather(*(fetch_data(s) for s in services))
concrete_list = list(results)  # Convert to a concrete list[str]
```

Here, `(fetch_data(s) for s in services)` is a **generator expression** that lazily yields 4 coroutine objects (`coro_0, coro_1, coro_2, coro_3`), and `*` unpacks them so Python calls `asyncio.gather(coro_0, coro_1, coro_2, coro_3)`.

### 1.5 Benchmarking Concurrency with `time.perf_counter()` and `:.3f`
To prove that tasks actually overlapped instead of running sequentially, measure wall-clock elapsed time:

```python
import time

start = time.perf_counter()
# ... await concurrent work ...
elapsed = time.perf_counter() - start
print(f"Completed in {elapsed:.3f}s")   # e.g., "Completed in 0.081s"
```

- **Why `time.perf_counter()` instead of `time.time()`?** `time.time()` returns wall-clock calendar time and can jump backward if the OS syncs its clock. `time.perf_counter()` is a high-resolution monotonic timer built specifically for measuring code duration.
- **What does `:.3f` mean?** Inside an f-string (`f"...{elapsed:.3f}..."`), the colon introduces a format specifier: `.3f` means *"format as a fixed-point float with 3 digits after the decimal point."*

### 1.6 Guarding Script Entry Points (`if __name__ == "__main__":`)
Every Python file has a built-in `__name__` variable:
- When you run a script directly (`python example_13.py`), Python sets `__name__ = "__main__"`, so the `if __name__ == "__main__":` block executes and starts `asyncio.run(main())`.
- When another file or test suite imports it (`import example_13`), `__name__` is the module name, so importing your helper coroutines does **not** accidentally launch an event loop.

---

## Part 2: Agentic AI Concepts Explained Simply

### 2.1 Parallel Tool Fan-Out
Before generating a diagnosis or research brief, an enterprise AI agent often needs 3–6 independent pieces of context:
- Fetch error logs from Datadog or Splunk (`0.3s`)
- Check recent GitHub deployments (`0.3s`)
- Query Prometheus or PagerDuty alerts (`0.3s`)
- Look up customer SLA tier in CRM (`0.3s`)

If the agent calls those tools **sequentially**, every reasoning turn stalls for `0.3s × 4 = 1.2s+` just waiting on network sockets. With **parallel tool fan-out** (`asyncio.gather`), the agent dispatches all 4 tool requests at the same instant and receives every observation in `~0.3s`—cutting I/O latency by **75%** while keeping the list of observations in deterministic order for the LLM prompt.

#### Example 1: Parallel Incident Context Gathering
```python
import asyncio

async def query_tool(tool_name: str, service: str, delay: float) -> str:
    await asyncio.sleep(delay)
    return f"[{tool_name}] {service}: ok"

async def gather_incident_context(service: str) -> None:
    observations = await asyncio.gather(
        query_tool("logs", service, 0.05),
        query_tool("deploys", service, 0.03),
        query_tool("alerts", service, 0.04),
    )
    for obs in observations:
        print(obs)

asyncio.run(gather_incident_context("checkout-api"))
```
**Output:**
```text
[logs] checkout-api: ok
[deploys] checkout-api: ok
[alerts] checkout-api: ok
```
Notice that even though `deploys` (`0.03s`) and `alerts` (`0.04s`) finish *before* `logs` (`0.05s`), `asyncio.gather` returns the list in the exact input order (`logs`, `deploys`, `alerts`), so your LLM prompt stays 100% deterministic!

### 2.2 Why Modern Agent Frameworks Are `async`-Native (and Dynamic Fan-Out)
Frameworks like **LangGraph**, **FastAPI**, **PydanticAI**, **OpenAI / Gemini async clients**, and the **MCP Python SDK** are built around `async def` and `asyncio` event loops so a single backend server can orchestrate hundreds of concurrent user sessions and parallel tool calls without spawning heavy OS threads for every waiting HTTP socket.

#### Example 2: Dynamic Multi-Source Tool Fan-Out with `*` Unpacking
```python
import asyncio

async def fetch_doc_snippet(source: str) -> str:
    await asyncio.sleep(0.02)
    return f"snippet({source})"

async def build_agent_context(sources: list[str]) -> None:
    snippets = await asyncio.gather(*(fetch_doc_snippet(s) for s in sources))
    context_block = " | ".join(snippets)
    print("Prompt context:", context_block)

asyncio.run(build_agent_context(["wiki", "jira", "runbook", "postmortem"]))
```
**Output:**
```text
Prompt context: snippet(wiki) | snippet(jira) | snippet(runbook) | snippet(postmortem)
```

*(Preview of Lesson 14: `asyncio.gather` fires every coroutine at once. When fanning out 50+ calls, Lesson 14 adds `asyncio.Semaphore` and `asyncio.TaskGroup` so you don't overwhelm downstream APIs with `429 Too Many Requests` errors.)*

---

## Practice: Run the Example & Exercise

1. **Run the worked example** to see single `await` vs. `asyncio.gather` and parallel diagnostic tool timing in action:
   ```bash
   python module_05_async_concurrency_and_apis/lessons/lesson_13_async_await_and_nonblocking_tools/example_13.py
   ```
2. **Complete the exercise** by opening `exercise_13.py` and replacing the `raise NotImplementedError(...)` placeholders in `async_lookup_service` and `gather_service_statuses`, then run the built-in self-checks:
   ```bash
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
