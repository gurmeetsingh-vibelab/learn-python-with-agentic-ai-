"""Lesson 14 Exercise: Rate-Limited & Timeout-Protected Tool Runner.

THE BIG PICTURE:
- Module 05 builds the Concurrent Research Agent (`project_concurrent_research_agent`),
  which queries multiple external sources in parallel, respects API rate limits, and
  streams live progress events to the user.
- This exercise is Step 2 of 3: capping concurrent requests with `asyncio.Semaphore`
  and isolating slow sources with per-worker `asyncio.timeout` inside `TaskGroup`.

THE PROBLEM WE ARE SOLVING:
- Production AI agents must stay within downstream API concurrency limits while ensuring
  one slow MCP server or external mirror never crashes or stalls healthy sibling tools.

HOW IT WORKS:
- `try: async with asyncio.timeout(timeout_s): ... except TimeoutError:` isolates
  timeouts inside each worker so `TaskGroup` never cancels sibling tasks.
- One shared `sem = asyncio.Semaphore(max_concurrency)` caps active in-flight workers.
- `tasks: list[asyncio.Task[str]]` preserves exact input order for `[t.result() for t in tasks]`.

How to solve:
1. Replace `raise NotImplementedError(...)` inside each function with your implementation
   (`NotImplementedError` is Python's standard placeholder error for unfinished tasks).
2. Run this file to verify your code against the built-in self-checks:
       python module_05_async_concurrency_and_apis/lessons/lesson_14_taskgroup_semaphores_and_rate_limits/exercise_14.py
"""

import asyncio
import sys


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

    Step-by-step hints:
    1. Create **one** shared semaphore outside the loop: `sem = asyncio.Semaphore(max_concurrency)`.
    2. Define a nested helper `async def run_one(name: str, delay: float) -> str:` that enters
       `async with sem:` and returns `await fetch_with_timeout(name, delay, timeout_s)`.
    3. Create `tasks: list[asyncio.Task[str]] = []`, then inside `async with asyncio.TaskGroup() as tg:`,
       loop `for name, delay in jobs:` and append `tg.create_task(run_one(name, delay))`.
    4. After exiting the `TaskGroup` block, `return [t.result() for t in tasks]`.
    """
    # TODO: Implement run_rate_limited_batch
    raise NotImplementedError("Implement run_rate_limited_batch()")


async def run_checks() -> bool:
    """Self-test checks: print [PASS]/[FAIL]/[TODO] and return True if all pass."""
    try:
        fast = await fetch_with_timeout("fast", 0.01, 0.05)
        assert fast == "fast:ok", f"Expected 'fast:ok', got {fast!r}"
        print("[PASS] Check 1: fetch_with_timeout completed fast task -> 'fast:ok'")

        slow = await fetch_with_timeout("slow", 0.10, 0.02)
        assert slow == "slow:timeout", f"Expected 'slow:timeout', got {slow!r}"
        print("[PASS] Check 2: fetch_with_timeout isolated slow task -> 'slow:timeout'")

        jobs = [("s1", 0.01), ("s2", 0.10), ("s3", 0.01), ("s4", 0.01)]
        results = await run_rate_limited_batch(jobs, max_concurrency=2, timeout_s=0.04)
        expected = ["s1:ok", "s2:timeout", "s3:ok", "s4:ok"]
        assert results == expected, f"Expected {expected}, got {results}"
        print("[PASS] Check 3: run_rate_limited_batch capped concurrency and isolated timeout")
        return True
    except NotImplementedError as exc:
        print(f"[TODO] {exc}")
        print("Hint: Complete the TODOs in fetch_with_timeout() and run_rate_limited_batch(), then re-run.")
        return False
    except AssertionError as exc:
        print(f"[FAIL] {exc}")
        return False


async def live_demo() -> None:
    """Short Live Scenario Demo using the learner's completed functions."""
    print("\n--- LIVE SCENARIO DEMO: Rate-Limited Research Batch ---")
    jobs = [("arxiv", 0.02), ("docs", 0.03), ("stale-mirror", 0.12), ("metrics", 0.02)]
    results = await run_rate_limited_batch(jobs, max_concurrency=2, timeout_s=0.05)
    for item in results:
        print(" ", item)


async def interactive_playground() -> None:
    """Interactive playground to test custom concurrency caps and timeouts."""
    print("\n--- INTERACTIVE PLAYGROUND (Lesson 14) ---")
    print("Test max_concurrency and timeout_s (Enter for defaults, 'q' to quit).")
    jobs = [("arxiv", 0.02), ("docs", 0.03), ("stale-mirror", 0.12), ("metrics", 0.02)]
    while True:
        try:
            raw_cap = input("Max concurrency [2]: ").strip()
            if raw_cap.lower() == "q":
                print("Exiting playground.")
                break
            raw_to = input("Timeout seconds [0.05]: ").strip()
            if raw_to.lower() == "q":
                print("Exiting playground.")
                break
        except (EOFError, KeyboardInterrupt):
            print("\nExiting playground.")
            break
        try:
            cap = int(raw_cap) if raw_cap else 2
            timeout_s = float(raw_to) if raw_to else 0.05
            if cap < 1 or timeout_s <= 0:
                print("  Please enter cap >= 1 and timeout > 0.\n")
                continue
        except ValueError:
            print("  Invalid number; try e.g. cap=2, timeout=0.05.\n")
            continue
        print("  Batch results:", await run_rate_limited_batch(jobs, cap, timeout_s), "\n")


async def main() -> None:
    if not await run_checks():
        sys.exit(1)
    await live_demo()
    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        await interactive_playground()


if __name__ == "__main__":
    asyncio.run(main())
