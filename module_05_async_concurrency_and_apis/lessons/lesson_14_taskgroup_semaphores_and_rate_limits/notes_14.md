# Lesson 14: `TaskGroup`, Semaphores, Timeouts & Rate Limits

---

## Part 1: Core Python — Structured Concurrency, `Semaphore`, and `asyncio.timeout`

### 1.1 Why `asyncio.gather()` Isn't Always Enough
Unbounded `asyncio.gather()` has two real-world weaknesses:
1. If you pass 100 tasks, it fires **all 100 requests simultaneously**—triggering `429 Too Many Requests` rate limits or exhausting database connections.
2. If one task crashes unexpectedly while another keeps running in the background, orphaned tasks can leak resources.

### 1.2 `asyncio.TaskGroup` (Python 3.11+ Structured Concurrency)
`TaskGroup` guarantees **no task is left behind**: every task created with `tg.create_task(...)` finishes (or is cleanly cancelled if a sibling raises an unhandled error) before execution exits the `async with` block!

```python
import asyncio

async def work(n: int) -> int:
    await asyncio.sleep(0.02)
    return n * 10

async def demo() -> None:
    async with asyncio.TaskGroup() as tg:
        tasks = [tg.create_task(work(i)) for i in range(1, 4)]
    # Reaching this line guarantees ALL tasks are finished!
    print([t.result() for t in tasks])   # [10, 20, 30]
```

### 1.3 `asyncio.Semaphore(limit)` — Enforcing a Concurrency Cap
Think of a `Semaphore(2)` like a coffee shop with **2 seats**: 5 tasks can arrive at once, but at most 2 can sit inside `async with sem:` simultaneously—the remaining 3 pause automatically until a seat frees up!

```python
sem = asyncio.Semaphore(2)

async def rate_limited_call(url: str) -> str:
    async with sem:                 # Acquires 1 permit (waits if 0 left)
        await asyncio.sleep(0.05)   # Releases permit automatically on exit!
        return f"OK: {url}"
```

### 1.4 `asyncio.timeout(seconds)` (Python 3.11+)
Sets a hard wall-clock deadline on any `async` block, raising `TimeoutError` if exceeded:
```python
try:
    async with asyncio.timeout(0.05):
        await asyncio.sleep(0.20)
except TimeoutError:
    print("Source timed out cleanly!")
```

---

## Part 2: Why This Matters in Agentic AI

When a research or diagnostics agent queries 8–20 external APIs/MCP tools in parallel:
1. **Rate-Limit Safety (`Semaphore`):** LLM providers and enterprise APIs enforce strict concurrency/RPM caps. A shared `Semaphore` lets your agent fan out safely at e.g. `max_concurrency=3` without hitting `429` bans.
2. **Latency Protection (`asyncio.timeout`):** One hung third-party server should **never** stall a user's entire chat turn for 60 seconds.
3. **Fault Isolation Inside `TaskGroup`:** Notice an essential pattern! If `TimeoutError` escapes a child task up into `TaskGroup`, `TaskGroup` cancels *all* other sibling tasks too. By catching `TimeoutError` **inside each worker**, `"slow_archive"` degrades gracefully to `"TIMEOUT"`, while `"kb_docs"`, `"incident_db"`, and `"metrics_api"` still succeed!

---

## Part 3: Walkthrough of `example_14.py`

In [example_14.py](example_14.py):
1. **Part A (`Simple Semaphore Cap`):**
   - Spawns 4 workers sharing `sem_a = asyncio.Semaphore(2)`.
   - Tracks `active` and `peak_active` counters to prove empirically that `peak_active` never exceeds `2`.
2. **Part B (`Rate-Limited Agent Source Queries`):**
   - Runs 4 sources (`0.02s`, `0.03s`, `0.15s`, `0.02s`) through `shared_sem = asyncio.Semaphore(2)` and `timeout_s=0.06`.
   - `fetch_source(...)` catches `TimeoutError` *locally* inside each task and returns `"slow_archive: TIMEOUT (> 0.06s)"` while the 3 fast sources succeed normally.

---

## Part 4: Guide for `exercise_14.py`

In [exercise_14.py](exercise_14.py), implement two coroutines:

1. **`fetch_with_timeout(name, delay, timeout_s)`**
   - Wrap `await asyncio.sleep(delay)` in `async with asyncio.timeout(timeout_s):` inside `try / except TimeoutError:`.
   - Return `f"{name}:ok"` or `f"{name}:timeout"`.

2. **`run_rate_limited_batch(jobs, max_concurrency, timeout_s)`**
   - Create **one** shared `sem = asyncio.Semaphore(max_concurrency)` *outside* the loop.
   - Define `async def run_one(name: str, delay: float) -> str:` that enters `async with sem:` and returns `await fetch_with_timeout(name, delay, timeout_s)`.
   - Spawn all tasks in `async with asyncio.TaskGroup() as tg:` and return `[t.result() for t in tasks]`.

Run both files:
```bash
python module_05_async_concurrency_and_apis/lessons/lesson_14_taskgroup_semaphores_and_rate_limits/example_14.py
python module_05_async_concurrency_and_apis/lessons/lesson_14_taskgroup_semaphores_and_rate_limits/exercise_14.py
```

---

## Common Pitfalls

1. **Creating `asyncio.Semaphore(...)` *inside* the worker function:** Each worker gets its own private semaphore and zero throttling happens! Always share one `Semaphore` across all workers.
2. **Letting per-tool `TimeoutError` escape into `TaskGroup`:** Uncaught exceptions inside `TaskGroup` cancel all sibling tasks and raise an `ExceptionGroup`. Catch expected per-tool failures inside each worker.
3. **Using `asyncio.Semaphore(0)`:** `0` permits means every task deadlocks forever waiting for a permit that never comes!

### Quick Check Questions
1. What happens if 5 workers each create their own `asyncio.Semaphore(2)` locally instead of sharing one? *(Answer: No throttling occurs—each worker sees its own 2 permits and all 5 run at once.)*
2. Why does `fetch_source` catch `TimeoutError` inside the worker instead of outside `TaskGroup`? *(Answer: Catching inside isolates the timeout so healthy sibling tools still finish.)*
3. What guarantees does `async with asyncio.TaskGroup() as tg:` provide over fire-and-forget tasks? *(Answer: Structured concurrency—all tasks complete or cancel cleanly before leaving the block.)*
