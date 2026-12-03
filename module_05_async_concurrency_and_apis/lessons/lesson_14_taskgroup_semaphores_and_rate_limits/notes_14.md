# Lesson 14: Core Python — `TaskGroup`, Semaphores, Timeouts & Rate Limits

---

## Part 1: Core Python — Structured Concurrency, Semaphores & Timeouts

Running 50 async tasks all at once with `asyncio.gather()` creates two problems:
1. You might overwhelm an external API and get `429 Too Many Requests` rate-limit errors.
2. One hung request can stall your entire program forever.

Python's `asyncio` (especially Python 3.11+) provides clean building blocks for both:

### 1. `asyncio.TaskGroup` (Structured Concurrency)
`async with asyncio.TaskGroup() as tg:` spawns tasks with `tg.create_task(...)` and automatically waits for **all** of them before leaving the `async with` block. If one crashes unexpectedly, `TaskGroup` cleanly cancels sibling tasks instead of leaking background tasks.

```python
async with asyncio.TaskGroup() as tg:
    t1 = tg.create_task(work("A"))
    t2 = tg.create_task(work("B"))
print(t1.result(), t2.result())
```

### 2. `asyncio.Semaphore(limit)` (Concurrency Cap)
Think of a **semaphore** as having `N` parking permits. Only `N` tasks can hold a permit and execute the protected section at the exact same moment:
```python
sem = asyncio.Semaphore(2)  # At most 2 concurrent API calls

async def limited_fetch(url: str) -> str:
    async with sem:
        await asyncio.sleep(0.05)
        return f"Fetched {url}"
```

### 3. `asyncio.timeout(seconds)` (Python 3.11+)
Wraps any async operation with a strict deadline, raising `TimeoutError` if exceeded:
```python
try:
    async with asyncio.timeout(0.05):
        await asyncio.sleep(0.20)
except TimeoutError:
    print("Timed out cleanly!")
```

---

## Part 2: Why This Matters in Agentic AI

When a deep-research or multi-tool agent queries 10 URLs or databases in parallel:
- **`asyncio.Semaphore(max_concurrency)`** prevents blowing past API RPM/TPM quotas.
- **Per-tool `asyncio.timeout(...)`** prevents one dead external server from hanging the user's chat response.
- **Task isolation** converts a single tool timeout into `"TIMEOUT: source X unavailable"` so the agent still finishes using the other 9 healthy sources!

---

## Part 3: Walkthrough of `example_14.py`

In [example_14.py](example_14.py):
1. **Part A (Simple Basics):** Runs 4 tasks through an `asyncio.Semaphore(2)` and tracks `active_now` vs `peak_active` to verify that at most 2 ever run at once.
2. **Part B (Rate-Limited & Timeout-Protected Tool Batch):**
   - Uses `asyncio.TaskGroup()` + `asyncio.Semaphore(2)` + `asyncio.timeout(0.06)` across 4 simulated knowledge sources where `"slow-archive"` takes `0.15s` and gets cleanly isolated as a timeout observation while the other 3 succeed.

---

## Part 4: Guide for `exercise_14.py`

Open [exercise_14.py](exercise_14.py) and implement:
1. `fetch_with_timeout(name, delay, timeout_s)`:
   - Use `async with asyncio.timeout(timeout_s):` around `await asyncio.sleep(delay)`.
   - Return `f"{name}:ok"`, or catch `TimeoutError` and return `f"{name}:timeout"`.
2. `run_rate_limited_batch(jobs, max_concurrency, timeout_s)`:
   - Create `sem = asyncio.Semaphore(max_concurrency)`.
   - Inside `async with asyncio.TaskGroup() as tg:`, run each `(name, delay)` under `async with sem:` and return all results in order.

Run `example_14.py` and `exercise_14.py`:
```bash
python module_05_async_concurrency_and_apis/lessons/lesson_14_taskgroup_semaphores_and_rate_limits/example_14.py
python module_05_async_concurrency_and_apis/lessons/lesson_14_taskgroup_semaphores_and_rate_limits/exercise_14.py
```

---

## Common Pitfalls

1. **Creating a new `Semaphore` inside each worker call:** A semaphore only coordinates tasks if **all** tasks share the **same** `Semaphore` instance!
2. **Forgetting to catch `TimeoutError` inside each worker:** If `TimeoutError` escapes into `TaskGroup`, `TaskGroup` cancels *all* sibling tasks too. Catch it per-tool when you want partial results to survive.

### Quick Check Questions
1. Why must all concurrent workers share the same `asyncio.Semaphore` object?
2. What happens if one task inside `asyncio.TaskGroup` raises an unhandled exception?
3. Why should per-tool timeouts be caught per worker in a multi-source agent?
