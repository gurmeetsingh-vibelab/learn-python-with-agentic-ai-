"""Lesson 14 Exercise: Rate-Limited & Timeout-Protected Tool Runner.

Goal:
Practice combining `asyncio.Semaphore`, `asyncio.timeout`, and `asyncio.TaskGroup`
so parallel tool calls stay within rate limits and isolate slow failures.

How to solve:
1. Complete `fetch_with_timeout` and `run_rate_limited_batch`.
2. Run this file to verify:
       python module_05_async_concurrency_and_apis/lessons/lesson_14_taskgroup_semaphores_and_rate_limits/exercise_14.py
"""

import asyncio


async def fetch_with_timeout(name: str, delay: float, timeout_s: float) -> str:
    """Sleep for `delay` inside `asyncio.timeout(timeout_s)`.

    Return `f"{name}:ok"` if completed in time, or `f"{name}:timeout"` on TimeoutError.
    """
    # TODO: Implement fetch_with_timeout
    raise NotImplementedError("Implement fetch_with_timeout()")


async def run_rate_limited_batch(
    jobs: list[tuple[str, float]],
    max_concurrency: int,
    timeout_s: float,
) -> list[str]:
    """Run all `(name, delay)` jobs using `asyncio.TaskGroup` and a shared `Semaphore(max_concurrency)`.

    Step-by-step hints:
    1. Create `sem = asyncio.Semaphore(max_concurrency)`.
    2. Define a small `async def run_one(name: str, delay: float) -> str:` that uses `async with sem:` and returns `await fetch_with_timeout(name, delay, timeout_s)`.
    3. Use `async with asyncio.TaskGroup() as tg:` to create one task per job, then return `[t.result() for t in tasks]`.
    """
    # TODO: Implement run_rate_limited_batch
    raise NotImplementedError("Implement run_rate_limited_batch()")


async def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    assert await fetch_with_timeout("fast", 0.01, 0.05) == "fast:ok"
    assert await fetch_with_timeout("slow", 0.10, 0.02) == "slow:timeout"

    jobs = [("s1", 0.01), ("s2", 0.10), ("s3", 0.01), ("s4", 0.01)]
    results = await run_rate_limited_batch(jobs, max_concurrency=2, timeout_s=0.04)
    assert results == ["s1:ok", "s2:timeout", "s3:ok", "s4:ok"]
    print("All Lesson 14 checks passed!")


if __name__ == "__main__":
    asyncio.run(run_checks())
