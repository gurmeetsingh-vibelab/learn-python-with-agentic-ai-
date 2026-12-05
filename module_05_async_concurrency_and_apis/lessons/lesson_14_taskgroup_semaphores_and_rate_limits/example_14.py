"""Lesson 14 Example: TaskGroup, Semaphores & Timeouts -> Rate-Limited Agent Tools.

WHAT WE ARE BUILDING:
- Part A: A `Semaphore(2)` concurrency cap demo with `nonlocal` peak-concurrency tracking
  inside an `asyncio.TaskGroup`.
- Part B: A rate-limited, timeout-isolated agent tool batch (`fetch_source`) that caps
  concurrent requests at 2 and isolates slow timeouts per worker.

WHY IT MATTERS:
- Unbounded `asyncio.gather()` can fire 100+ API calls at once, triggering `429 Too Many
  Requests` bans or hanging the entire agent turn on one slow endpoint.
- Combining `Semaphore` + `TaskGroup` + per-worker `asyncio.timeout` keeps throughput high,
  respects API quotas, and guarantees healthy sibling tools still succeed.

HOW IT WORKS:
1. Create ONE shared `asyncio.Semaphore(2)` and pass it to every worker.
2. `async with sem:` acquires a permit (pausing if 0 remain) and always releases it on exit.
3. `async with asyncio.timeout(timeout_s):` inside `try / except TimeoutError:` isolates
   slow calls so `TaskGroup` does not cancel healthy sibling tasks.
4. After exiting `async with asyncio.TaskGroup() as tg:`, all tasks are guaranteed done
   and `t.result()` returns results in submission order.

Run this file:
    python module_05_async_concurrency_and_apis/lessons/lesson_14_taskgroup_semaphores_and_rate_limits/example_14.py
"""

import asyncio


async def fetch_source(
    source_name: str,
    simulated_delay: float,
    sem: asyncio.Semaphore,
    timeout_s: float,
) -> str:
    """Fetch a data source under a shared concurrency cap and per-call timeout."""
    # `async with sem:` acquires 1 permit on entry (pausing if 0 permits remain)
    # and ALWAYS releases the permit on exit—even if a timeout or error occurs.
    async with sem:
        try:
            # `asyncio.timeout(timeout_s)` cancels the inner block and raises `TimeoutError`
            # if execution exceeds `timeout_s` seconds.
            async with asyncio.timeout(timeout_s):
                await asyncio.sleep(simulated_delay)
                return f"{source_name}: OK ({simulated_delay:.2f}s)"
        except TimeoutError:
            # Catching `TimeoutError` HERE (inside each worker) isolates the failure so
            # sibling tasks inside the TaskGroup keep running instead of being cancelled.
            return f"{source_name}: TIMEOUT (> {timeout_s:.2f}s)"


async def main() -> None:
    """Run Part A (semaphore cap demo) and Part B (rate-limited agent batch)."""
    # ------------------------------------------------------------------
    # PART A: Simple Semaphore Concurrency Cap Demo
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE SEMAPHORE CAP (MAX 2 AT ONCE) ===")
    sem_a = asyncio.Semaphore(2)  # Only 2 workers may enter `async with sem_a:` together
    active = 0
    peak_active = 0

    async def worker(idx: int) -> None:
        # `nonlocal` lets this nested function rebind `active` and `peak_active`
        # from `main()`'s scope instead of creating shadow local variables.
        nonlocal active, peak_active
        async with sem_a:
            active += 1
            peak_active = max(peak_active, active)
            await asyncio.sleep(0.02)
            active -= 1
            print(f"  Worker {idx} finished")

    # `asyncio.TaskGroup()` (Python 3.11+) provides structured concurrency:
    # exiting the `async with` block guarantees every created task has finished.
    async with asyncio.TaskGroup() as tg:
        for i in range(4):
            tg.create_task(worker(i))
    print(f"Peak simultaneous workers observed: {peak_active} (cap was 2)\n")

    # ------------------------------------------------------------------
    # PART B: Rate-Limited & Timeout-Isolated Agent Tool Batch
    # ------------------------------------------------------------------
    print("=== PART B: RATE-LIMITED AGENT SOURCE QUERIES ===")
    shared_sem = asyncio.Semaphore(2)  # Shared across ALL 4 tasks -> max 2 concurrent requests
    sources = [
        ("kb_docs", 0.02),
        ("incident_db", 0.03),
        ("slow_archive", 0.15),  # Exceeds 0.06s timeout -> isolated cleanly
        ("metrics_api", 0.02),
    ]

    # Store each `Task[str]` handle so we can read `.result()` in input order afterward
    tasks: list[asyncio.Task[str]] = []
    async with asyncio.TaskGroup() as tg:
        for name, delay in sources:  # Tuple unpacking: ("kb_docs", 0.02) -> name, delay
            tasks.append(
                tg.create_task(fetch_source(name, delay, shared_sem, timeout_s=0.06))
            )

    # Safe to call `t.result()` here because TaskGroup guarantees all tasks are complete
    for t in tasks:
        print(" ", t.result())


if __name__ == "__main__":
    asyncio.run(main())
