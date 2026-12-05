"""Lesson 14 Exercise: Rate-Limited & Timeout-Protected Tool Runner.

WHAT WE ARE BUILDING:
1. `fetch_with_timeout(name, delay, timeout_s)`: A single tool-call wrapper that enforces
   a per-call wall-clock deadline and degrades gracefully to `"{name}:timeout"`.
2. `run_rate_limited_batch(jobs, max_concurrency, timeout_s)`: A structured batch runner
   using `asyncio.TaskGroup` and one shared `asyncio.Semaphore(max_concurrency)`.

WHY IT MATTERS:
- Production AI agents must stay within downstream API concurrency limits while ensuring
  one slow MCP server or external API never crashes or stalls healthy sibling tools.

HOW IT WORKS:
- `try: async with asyncio.timeout(timeout_s): ... except TimeoutError:` isolates
  timeouts inside each worker so `TaskGroup` never cancels sibling tasks.
- One shared `sem = asyncio.Semaphore(max_concurrency)` caps active in-flight workers.
- `tasks: list[asyncio.Task[str]]` preserves exact input order for `[t.result() for t in tasks]`.

How to solve:
1. Replace `raise NotImplementedError(...)` inside each function with your implementation
   (`NotImplementedError` is Python's standard placeholder error for unfinished tasks).
2. Run this file to verify your code against the built-in `assert` self-checks:
       python module_05_async_concurrency_and_apis/lessons/lesson_14_taskgroup_semaphores_and_rate_limits/exercise_14.py
"""

import asyncio


async def fetch_with_timeout(name: str, delay: float, timeout_s: float) -> str:
    """Sleep for `delay` seconds inside `asyncio.timeout(timeout_s)`.

    Return `f"{name}:ok"` if completed in time, or `f"{name}:timeout"` on `TimeoutError`.

    Worked Examples:
    - `await fetch_with_timeout("fast", 0.01, 0.05)` -> `"fast:ok"` (0.01s < 0.05s)
    - `await fetch_with_timeout("slow", 0.10, 0.02)` -> `"slow:timeout"` (0.10s > 0.02s)

    Step-by-step hints:
    1. Open a `try:` block and enter `async with asyncio.timeout(timeout_s):`.
    2. Inside it, run `await asyncio.sleep(delay)` and `return f"{name}:ok"`.
    3. Catch `except TimeoutError:` and `return f"{name}:timeout"` so the timeout is isolated.
    """
    # TODO: Implement fetch_with_timeout
    raise NotImplementedError("Implement fetch_with_timeout()")


async def run_rate_limited_batch(
    jobs: list[tuple[str, float]],
    max_concurrency: int,
    timeout_s: float,
) -> list[str]:
    """Run all `(name, delay)` jobs using `asyncio.TaskGroup` and a shared `Semaphore(max_concurrency)`.

    Parameters:
    - `jobs: list[tuple[str, float]]`: List of `(job_name, delay_seconds)` tuples.
    - `max_concurrency: int`: Maximum number of jobs allowed to run simultaneously.
    - `timeout_s: float`: Per-job wall-clock deadline in seconds.

    Worked Example:
    - Input: `jobs=[("s1", 0.01), ("s2", 0.10), ("s3", 0.01), ("s4", 0.01)]`,
      `max_concurrency=2`, `timeout_s=0.04`
    - Expected output: `["s1:ok", "s2:timeout", "s3:ok", "s4:ok"]`
      (Notice `"s2"` times out without cancelling `"s1"`, `"s3"`, or `"s4"`, and output order
      matches the input `jobs` list.)

    Step-by-step hints:
    1. Create **one** shared semaphore outside the loop: `sem = asyncio.Semaphore(max_concurrency)`.
    2. Define a nested helper `async def run_one(name: str, delay: float) -> str:` that enters
       `async with sem:` and returns `await fetch_with_timeout(name, delay, timeout_s)`.
    3. Create `tasks: list[asyncio.Task[str]] = []`, then inside `async with asyncio.TaskGroup() as tg:`,
       loop `for name, delay in jobs:` and append `tg.create_task(run_one(name, delay))`.
    4. After exiting the `TaskGroup` block (when every task is guaranteed complete),
       `return [t.result() for t in tasks]`.
    """
    # TODO: Implement run_rate_limited_batch
    raise NotImplementedError("Implement run_rate_limited_batch()")


async def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    # Check 1: Fast task completes before 0.05s deadline
    assert await fetch_with_timeout("fast", 0.01, 0.05) == "fast:ok"
    # Check 2: Slow task exceeds 0.02s deadline and degrades gracefully to ":timeout"
    assert await fetch_with_timeout("slow", 0.10, 0.02) == "slow:timeout"

    # Check 3: Batch with max_concurrency=2 isolates "s2" timeout and preserves input order
    jobs = [("s1", 0.01), ("s2", 0.10), ("s3", 0.01), ("s4", 0.01)]
    results = await run_rate_limited_batch(jobs, max_concurrency=2, timeout_s=0.04)
    expected = ["s1:ok", "s2:timeout", "s3:ok", "s4:ok"]
    assert results == expected, f"Expected {expected}, got {results}"
    print("All Lesson 14 checks passed!")


if __name__ == "__main__":
    asyncio.run(run_checks())
