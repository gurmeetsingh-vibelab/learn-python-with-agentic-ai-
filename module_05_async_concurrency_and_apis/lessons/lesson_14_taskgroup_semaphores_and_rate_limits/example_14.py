"""Lesson 14 Example: TaskGroup, Semaphores & Timeouts -> Rate-Limited Agent Tools.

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
    async with sem:
        try:
            async with asyncio.timeout(timeout_s):
                await asyncio.sleep(simulated_delay)
                return f"{source_name}: OK ({simulated_delay:.2f}s)"
        except TimeoutError:
            return f"{source_name}: TIMEOUT (> {timeout_s:.2f}s)"


async def main() -> None:
    # ------------------------------------------------------------------
    # PART A: Simple Semaphore Concurrency Cap Demo
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE SEMAPHORE CAP (MAX 2 AT ONCE) ===")
    sem_a = asyncio.Semaphore(2)
    active = 0
    peak_active = 0

    async def worker(idx: int) -> None:
        nonlocal active, peak_active
        async with sem_a:
            active += 1
            peak_active = max(peak_active, active)
            await asyncio.sleep(0.02)
            active -= 1
            print(f"  Worker {idx} finished")

    async with asyncio.TaskGroup() as tg:
        for i in range(4):
            tg.create_task(worker(i))
    print(f"Peak simultaneous workers observed: {peak_active} (cap was 2)\n")

    # ------------------------------------------------------------------
    # PART B: Rate-Limited & Timeout-Isolated Agent Tool Batch
    # ------------------------------------------------------------------
    print("=== PART B: RATE-LIMITED AGENT SOURCE QUERIES ===")
    shared_sem = asyncio.Semaphore(2)  # Max 2 concurrent requests
    sources = [
        ("kb_docs", 0.02),
        ("incident_db", 0.03),
        ("slow_archive", 0.15),  # Exceeds 0.06s timeout -> isolated cleanly
        ("metrics_api", 0.02),
    ]

    tasks: list[asyncio.Task[str]] = []
    async with asyncio.TaskGroup() as tg:
        for name, delay in sources:
            tasks.append(tg.create_task(fetch_source(name, delay, shared_sem, timeout_s=0.06)))

    for t in tasks:
        print(" ", t.result())


if __name__ == "__main__":
    asyncio.run(main())
