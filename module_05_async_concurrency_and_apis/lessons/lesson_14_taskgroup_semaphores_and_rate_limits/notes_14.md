# Lesson 14: `TaskGroup`, Semaphores, Timeouts & Rate Limits

---

## Glossary: Key Terms Used in This Lesson (With Explanations & Examples)

| Term | Plain-English Explanation | Concrete Example |
| :--- | :--- | :--- |
| **`asyncio.TaskGroup`** | Python 3.11+ context manager for **structured concurrency**: spawns child tasks and refuses to exit the `async with` block until all tasks finish or cleanly cancel. | `async with asyncio.TaskGroup() as tg:` |
| **`tg.create_task(coro)`** | Schedules a coroutine as a background `Task` inside `tg` immediately, returning a `Task` handle you can inspect after the `TaskGroup` exits. | `tasks.append(tg.create_task(worker(i)))` |
| **`asyncio.Task[str]`** | Type hint for a scheduled task handle that will eventually produce a `str` result (`list[asyncio.Task[str]]` is a list of such handles). | `tasks: list[asyncio.Task[str]] = []` |
| **`t.result()`** | Reads the return value of a completed `Task` handle—safe to call right after exiting `async with asyncio.TaskGroup() as tg:`. | `[t.result() for t in tasks]` |
| **`asyncio.Semaphore(limit)`** | A concurrency gate holding `limit` permits. Tasks acquire 1 permit before running and wait automatically whenever all permits are busy. | `sem = asyncio.Semaphore(2)` |
| **`async with`** | Asynchronous context manager syntax that runs async setup on entry (`__aenter__`) and **guaranteed** cleanup on exit (`__aexit__`), even if an error happens. | `async with sem:` / `async with asyncio.timeout(0.06):` |
| **`asyncio.timeout(seconds)`** | Python 3.11+ async context manager that enforces a hard wall-clock deadline on the block inside it, cancelling it and raising `TimeoutError` if exceeded. | `async with asyncio.timeout(0.06):` |
| **`try / except TimeoutError`** | Catches a deadline expiration locally so a single slow call can return a fallback string instead of crashing the whole batch. | `except TimeoutError: return f"{name}:timeout"` |
| **`nonlocal`** | Keyword inside a nested `def` / `async def` telling Python to modify a variable from the enclosing function's scope rather than creating a new local variable. | `nonlocal active, peak_active` |
| **Structured Concurrency** | Design guarantee that child tasks live strictly inside a clear code block (`TaskGroup`)—zero orphaned background tasks or leaked sockets. | Exiting `async with tg:` means 100% done |
| **Fault Isolation** | Handling expected per-tool errors (`TimeoutError`) inside each worker so one failing API never aborts healthy sibling tools in the same `TaskGroup`. | `"slow_archive"` times out while `"kb_docs"` succeeds |
| **`list[tuple[str, float]]`** | Type hint describing a list where every element is a 2-item pair: a `str` name followed by a `float` delay. | `[("s1", 0.01), ("s2", 0.10)]` |
| **Tuple Unpacking (`for a, b in ...`)** | Splits each 2-item tuple directly into two named loop variables on every iteration. | `for name, delay in sources:` |
| **Keyword Arguments (`name=val`)** | Passing arguments by parameter name instead of position, making calls self-documenting and harder to mix up. | `fetch_source(..., timeout_s=0.06)` |

---

## Part 1: Core Python — Every Concept & Syntax Used in Lesson 14

### 1.1 Why Unbounded `asyncio.gather()` Isn't Always Enough
`asyncio.gather()` from Lesson 13 fires **every** coroutine at the exact same millisecond. That creates two production problems:
1. **Rate-Limit Bans & Exhausted Pools:** Passing 100 API calls to `gather` opens 100 simultaneous connections—triggering `429 Too Many Requests` or running out of database connections.
2. **Orphaned Tasks on Partial Failure:** If one background task fails mid-run without structured cleanup, sibling tasks can outlive the caller and leak resources.

Lesson 14 solves both using `asyncio.TaskGroup`, `asyncio.Semaphore`, and `asyncio.timeout`.

### 1.2 Structured Concurrency with `asyncio.TaskGroup` (Python 3.11+)
`TaskGroup` guarantees **no task is left behind**: every task created with `tg.create_task(...)` finishes (or is cleanly cancelled if an unhandled exception escapes) before Python executes the line after the `async with` block:

```python
import asyncio

async def work(n: int) -> int:
    await asyncio.sleep(0.02)
    return n * 10

async def demo() -> None:
    tasks: list[asyncio.Task[int]] = []
    async with asyncio.TaskGroup() as tg:
        for i in range(1, 4):
            tasks.append(tg.create_task(work(i)))
    # Reaching this line guarantees ALL 3 tasks are finished!
    print([t.result() for t in tasks])   # [10, 20, 30]
```

Notice two subtle details:
- `tasks: list[asyncio.Task[int]] = []` stores the `Task` handles in submission order.
- Calling `t.result()` inside `[t.result() for t in tasks]` retrieves each return value in that exact order once `TaskGroup` exits. (Calling `t.result()` *before* a task finishes would raise `InvalidStateError`—exiting `TaskGroup` makes it guaranteed safe.)

### 1.3 `async with` and `asyncio.Semaphore(limit)` — Capping Concurrency
Think of `asyncio.Semaphore(2)` as a coffee shop with **2 seats**: 4 tasks can arrive at once, but at most 2 can sit inside `async with sem:` simultaneously. Tasks 3 and 4 automatically pause until one of the first two exits `async with sem:` and returns its seat:

```python
sem = asyncio.Semaphore(2)  # Create ONCE and share across all workers

async def rate_limited_call(url: str) -> str:
    async with sem:                 # Acquires 1 permit (waits if 0 permits left)
        await asyncio.sleep(0.05)   # Releases permit automatically when block exits!
        return f"OK: {url}"
```

Why `async with` instead of manually calling `await sem.acquire()` and `sem.release()`? Because `async with` **always** releases the permit on exit—even if an exception or `return` occurs inside the block—preventing permanent permit leaks.

### 1.4 Nested Functions & `nonlocal` State Tracking
In `example_14.py` Part A, `worker` is defined *inside* `main()` and tracks `active` and `peak_active`:

```python
async def outer() -> None:
    active = 0
    peak_active = 0

    async def worker() -> None:
        nonlocal active, peak_active   # Required to reassign outer variables!
        active += 1
        peak_active = max(peak_active, active)
        await asyncio.sleep(0.01)
        active -= 1
```

Without `nonlocal active, peak_active`, writing `active += 1` inside `worker` would make Python treat `active` as a brand-new local variable inside `worker`, raising `UnboundLocalError: cannot access local variable 'active'`. `nonlocal` tells Python: *"Bind to the `active` and `peak_active` variables in the enclosing `outer()` function."* (Note: `max(peak_active, active)` keeps the highest simultaneous count ever seen.)

### 1.5 Deadlines with `asyncio.timeout(seconds)` and `try / except TimeoutError`
`asyncio.timeout(seconds)` (Python 3.11+) is an async context manager that enforces a strict wall-clock budget:

```python
try:
    async with asyncio.timeout(0.05):
        await asyncio.sleep(0.20)
        return "ok"
except TimeoutError:
    return "timeout"
```

If the inner block finishes within `0.05s`, `asyncio.timeout` exits quietly and `"ok"` is returned. If the deadline expires, `asyncio.timeout` cancels the awaited operation and raises `TimeoutError`, which the `except TimeoutError:` block catches cleanly.

### 1.6 Tuple Lists, Tuple Unpacking & Keyword Arguments
In `example_14.py` and `exercise_14.py`, jobs are stored as `list[tuple[str, float]]`—a list of `(name, delay)` pairs:

```python
sources = [("kb_docs", 0.02), ("slow_archive", 0.15)]
for name, delay in sources:   # Unpacks each 2-tuple directly into `name` and `delay`
    ...
```

When calling functions with several numbers (`max_concurrency`, `timeout_s`), **keyword arguments** like `run_rate_limited_batch(jobs, max_concurrency=2, timeout_s=0.04)` prevent accidentally swapping two numeric arguments.

---

## Part 2: Agentic AI Concepts Explained Simply

### 2.1 Rate-Limit Protection (`Semaphore`)
Enterprise LLM providers, vector databases, and SaaS APIs (Jira, GitHub, Slack) enforce strict **concurrency** and **requests-per-minute (RPM)** limits. If an agent fan-outs 25 document lookups with unbounded `gather()`, the API blocks your key with `HTTP 429 Too Many Requests`. Wrapping tool calls in a shared `asyncio.Semaphore(max_concurrency)` lets your agent run batches quickly (e.g. 2–5 in flight at once) while respecting downstream quotas.

### 2.2 Latency Budgets (`asyncio.timeout`)
In interactive agent UX, one hung third-party MCP server or slow archive endpoint should **never** stall a user's turn for 60 seconds. Attaching a per-tool `asyncio.timeout(timeout_s)` caps worst-case wait time deterministically.

### 2.3 Fault Isolation Inside `TaskGroup` (Why Catch Location Matters!)
Look closely at **where** `try / except TimeoutError:` sits:
- **If `TimeoutError` escapes a child task up into `TaskGroup`:** `TaskGroup` treats an unhandled child exception as a group failure—it **immediately cancels every other sibling task** and raises an `ExceptionGroup`! One slow archive would abort `"kb_docs"`, `"incident_db"`, and `"metrics_api"`.
- **If `TimeoutError` is caught *inside* each worker:** The worker returns a structured fallback string (`"slow_archive: TIMEOUT (> 0.06s)"`), exits normally, and all healthy sibling tools finish with real data. The agent can then answer the user using the 3 healthy sources and note that the 4th source timed out!

*(Bonus insight: Notice the order of `async with sem:` vs `async with asyncio.timeout(...)`: in `fetch_source`, `timeout` is **inside** `async with sem:`, so the timeout measures actual execution time once a concurrency slot is granted, rather than timing out while merely waiting in the semaphore queue.)*

---

## Part 3: Line-by-Line Walkthrough of `example_14.py`

Open [example_14.py](example_14.py) and trace its execution:

1. **Worker Function `fetch_source` (Lines 17–36):**
   - Accepts `source_name: str`, `simulated_delay: float`, shared `sem: asyncio.Semaphore`, and `timeout_s: float`.
   - Line 26: `async with sem:` acquires one concurrency permit before starting the call and releases it automatically when `fetch_source` returns.
   - Lines 27–36: Enters `async with asyncio.timeout(timeout_s):` inside `try / except TimeoutError:`. Fast calls return `f"{source_name}: OK ({simulated_delay:.2f}s)"`; slow calls catch `TimeoutError` locally and return `f"{source_name}: TIMEOUT (> {timeout_s:.2f}s)"`.
2. **Part A — Semaphore Cap Demo (Lines 44–65):**
   - Line 45: Creates `sem_a = asyncio.Semaphore(2)`.
   - Lines 46–47: Initializes `active = 0` and `peak_active = 0`.
   - Lines 49–58: Defines nested `worker(idx)` using `nonlocal active, peak_active` (line 52). Increments `active`, records `peak_active = max(peak_active, active)`, sleeps `0.02s`, decrements `active`, and prints completion.
   - Lines 62–64: Spawns 4 workers inside `async with asyncio.TaskGroup() as tg:`. Because `sem_a` only has 2 permits, `peak_active` is guaranteed to be `2` (never `3` or `4`).
3. **Part B — Rate-Limited Agent Source Queries (Lines 70–89):**
   - Line 71: Creates **one** `shared_sem = asyncio.Semaphore(2)`.
   - Lines 72–77: Defines 4 `(name, delay)` tuples; `"slow_archive"` takes `0.15s`, exceeding the `0.06s` deadline.
   - Lines 80–85: Loops with tuple unpacking `for name, delay in sources:`, scheduling each call via `tg.create_task(...)` and keeping typed handles in `tasks: list[asyncio.Task[str]]`.
   - Lines 88–89: After `TaskGroup` exits, prints `t.result()` in original list order: `"kb_docs: OK"`, `"incident_db: OK"`, `"slow_archive: TIMEOUT (> 0.06s)"`, `"metrics_api: OK"`.
4. **Entry Point (Lines 92–93):**
   - `if __name__ == "__main__": asyncio.run(main())`.

---

## Part 4: Step-by-Step Guide for `exercise_14.py`

Open [exercise_14.py](exercise_14.py) and implement the two functions while keeping signatures and `run_checks()` untouched:

1. **`fetch_with_timeout(name: str, delay: float, timeout_s: float) -> str` (Lines 17–32):**
   - Wrap `await asyncio.sleep(delay)` in `async with asyncio.timeout(timeout_s):` inside a `try / except TimeoutError:` block:
     ```python
     try:
         async with asyncio.timeout(timeout_s):
             await asyncio.sleep(delay)
             return f"{name}:ok"
     except TimeoutError:
         return f"{name}:timeout"
     ```
   - Checks 1 and 2 (lines 70–72) test `"fast"` (`0.01s < 0.05s` -> `"fast:ok"`) and `"slow"` (`0.10s > 0.02s` -> `"slow:timeout"`).

2. **`run_rate_limited_batch(jobs: list[tuple[str, float]], max_concurrency: int, timeout_s: float) -> list[str]` (Lines 35–64):**
   - Create **one** shared semaphore outside the loop: `sem = asyncio.Semaphore(max_concurrency)`.
   - Define a nested helper `async def run_one(name: str, delay: float) -> str:` that enters `async with sem:` and returns `await fetch_with_timeout(name, delay, timeout_s)`.
   - Create `tasks: list[asyncio.Task[str]] = []`, open `async with asyncio.TaskGroup() as tg:`, loop `for name, delay in jobs:`, and append `tg.create_task(run_one(name, delay))`.
   - Return `[t.result() for t in tasks]` after exiting the `TaskGroup` block.
   - Check 3 (lines 75–78) passes 4 jobs with `max_concurrency=2` and `timeout_s=0.04` and asserts `["s1:ok", "s2:timeout", "s3:ok", "s4:ok"]`.

Run both files from the repository root:
```bash
python module_05_async_concurrency_and_apis/lessons/lesson_14_taskgroup_semaphores_and_rate_limits/example_14.py
python module_05_async_concurrency_and_apis/lessons/lesson_14_taskgroup_semaphores_and_rate_limits/exercise_14.py
```

---

## Common Pitfalls

1. **Creating `asyncio.Semaphore(...)` *inside* the worker function:** Each worker receives its own private semaphore with fresh permits, so zero throttling occurs and all tasks run at once. Always create **one** `Semaphore` outside and share it.
2. **Letting per-tool `TimeoutError` escape into `TaskGroup`:** Uncaught exceptions inside `TaskGroup` cancel every sibling task and raise an `ExceptionGroup`. Catch expected tool failures (`TimeoutError`) *inside* each worker.
3. **Forgetting `nonlocal` when updating an enclosing variable inside a nested async worker:** Python raises `UnboundLocalError` if a nested function assigns to (`+=`) an outer function's variable without declaring `nonlocal`.
4. **Initializing `asyncio.Semaphore(0)`:** Zero permits means the very first `async with sem:` waits forever—a silent deadlock.

### Quick Check Questions
1. What happens if 5 workers each instantiate their own `asyncio.Semaphore(2)` locally instead of sharing one? *(Answer: No throttling happens—each worker gets its own 2 permits and all 5 run simultaneously.)*
2. Why does `fetch_source` catch `TimeoutError` inside the worker instead of wrapping the entire `TaskGroup` in `try / except`? *(Answer: Catching inside each worker isolates the timeout so healthy sibling tools still complete instead of being cancelled by `TaskGroup`.)*
3. What guarantee does `async with asyncio.TaskGroup() as tg:` give when execution reaches the line right after the block? *(Answer: Structured concurrency—every task created inside `tg` has completely finished or cleanly cancelled, making `t.result()` safe to call.)*
4. Why is `nonlocal active, peak_active` required in `example_14.py`'s `worker()` function? *(Answer: Because `worker` reassigns `active` and `peak_active` defined in the enclosing `main()` scope; without `nonlocal`, Python treats them as uninitialized local variables.)*
5. Why should `async with asyncio.timeout(...)` sit *inside* `async with sem:` when rate-limiting API calls? *(Answer: Placing `timeout` inside `sem` measures the actual call duration after acquiring a concurrency slot, rather than timing out tasks while they wait in the queue.)*
