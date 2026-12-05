"""Lesson 13 Exercise: Build Non-Blocking Async Tool Calls.

THE BIG PICTURE:
- Module 05 builds the Concurrent Research Agent (`project_concurrent_research_agent`),
  which queries multiple external sources in parallel, respects API rate limits, and
  streams live progress events to the user.
- This exercise is Step 1 of 3: building non-blocking `async def` source lookups and
  fanning out over a dynamic list of targets with `asyncio.gather()`.

THE PROBLEM WE ARE SOLVING:
- Hardcoding 3 separate `gather(a(), b(), c())` calls breaks as soon as the list of
  research sources or services is dynamic at runtime.
- Generator expressions `(fn(x) for x in items)` paired with `*` unpacking let an agent
  fan out over any number of targets in a single clean line.

HOW IT WORKS:
- `await asyncio.sleep(delay)` suspends only the current coroutine, letting the event
  loop overlap every service check.
- `asyncio.gather(*(async_lookup_service(s) for s in services))` unpacks the lazy
  generator of coroutine objects into positional arguments for `gather`.
- `run_checks()` verifies both exact ordering and wall-clock concurrency (`elapsed < 0.10s`).

How to solve:
1. Replace `raise NotImplementedError(...)` inside each function with your implementation
   (`NotImplementedError` is Python's standard placeholder error for unfinished tasks).
2. Run this file to verify your code against the built-in self-checks:
       python module_05_async_concurrency_and_apis/lessons/lesson_13_async_await_and_nonblocking_tools/exercise_13.py
"""

import asyncio
import sys
import time


async def async_lookup_service(service_name: str, delay: float = 0.03) -> str:
    """Wait asynchronously for `delay` seconds, then return '<service_name>:healthy'.

    Parameters:
    - `service_name: str`: Name of the microservice or source to check (e.g. `"auth-api"`).
    - `delay: float = 0.03`: Optional non-blocking wait in seconds (defaults to `0.03`).

    Worked Examples:
    - `await async_lookup_service("auth-api", delay=0.01)` -> `"auth-api:healthy"`
    - `await async_lookup_service("billing")` -> `"billing:healthy"`

    Step-by-step hints:
    1. Call `await asyncio.sleep(delay)` so the event loop can run other tasks while waiting.
       (Never use `time.sleep(delay)` inside an `async def` function—that freezes the loop!)
    2. Return the formatted string `f"{service_name}:healthy"`.
    """
    # TODO: Implement async_lookup_service using `await asyncio.sleep(delay)`
    raise NotImplementedError("Implement async_lookup_service()")


async def gather_service_statuses(services: list[str]) -> list[str]:
    """Run `async_lookup_service` for every service in `services` concurrently.

    Worked Example:
    - Input: `["auth", "billing", "orders", "search"]`
    - Expected output: `["auth:healthy", "billing:healthy", "orders:healthy", "search:healthy"]`
    - Timing requirement: All 4 calls (each defaulting to 0.03s) must overlap concurrently
      so total elapsed wall-clock time is `< 0.10s` (sequential execution would take `>= 0.12s`).

    Step-by-step hints:
    1. Create one coroutine per service using a generator expression:
       `(async_lookup_service(s) for s in services)`
    2. Unpack those coroutines as separate positional arguments into `asyncio.gather(...)`:
       `results = await asyncio.gather(*(async_lookup_service(s) for s in services))`
    3. Convert `results` with `list(results)` and `return` it so the return type matches `list[str]`.
    """
    # TODO: Implement gather_service_statuses using asyncio.gather
    raise NotImplementedError("Implement gather_service_statuses()")


async def run_checks() -> bool:
    """Self-test checks: print [PASS]/[FAIL]/[TODO] and return True if all pass."""
    try:
        single = await async_lookup_service("auth-api", delay=0.01)
        assert single == "auth-api:healthy", f"Expected 'auth-api:healthy', got {single!r}"
        print("[PASS] Check 1: async_lookup_service returned 'auth-api:healthy'")

        start = time.perf_counter()
        results = await gather_service_statuses(["auth", "billing", "orders", "search"])
        elapsed = time.perf_counter() - start
        expected = ["auth:healthy", "billing:healthy", "orders:healthy", "search:healthy"]
        assert results == expected, f"Expected {expected}, got {results}"
        print("[PASS] Check 2: gather_service_statuses preserved input order")

        assert elapsed < 0.10, f"Expected concurrent execution (< 0.10s), took {elapsed:.3f}s"
        print(f"[PASS] Check 3: 4 concurrent checks finished in {elapsed:.3f}s (< 0.10s)")
        return True
    except NotImplementedError as exc:
        print(f"[TODO] {exc}")
        print("Hint: Complete the TODOs in async_lookup_service() and gather_service_statuses(), then re-run.")
        return False
    except AssertionError as exc:
        print(f"[FAIL] {exc}")
        return False


async def live_demo() -> None:
    """Short Live Scenario Demo using the learner's completed functions."""
    print("\n--- LIVE SCENARIO DEMO: Concurrent Source Health Fan-Out ---")
    targets = ["arxiv-api", "docs-index", "github-search", "vector-db", "status-feed"]
    start = time.perf_counter()
    statuses = await gather_service_statuses(targets)
    elapsed = time.perf_counter() - start
    for status in statuses:
        print(" ", status)
    print(f"Checked {len(targets)} sources concurrently in {elapsed:.3f}s")


async def interactive_playground() -> None:
    """Interactive playground to test custom comma-separated service lists."""
    print("\n--- INTERACTIVE PLAYGROUND (Lesson 13) ---")
    print("Enter comma-separated source names (Enter for default, 'q' to quit).")
    while True:
        try:
            raw = input("Sources [arxiv, docs, github]: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting playground.")
            break
        if raw.lower() == "q":
            print("Exiting playground.")
            break
        services = [s.strip() for s in raw.split(",") if s.strip()] if raw else ["arxiv", "docs", "github"]
        start = time.perf_counter()
        results = await gather_service_statuses(services)
        elapsed = time.perf_counter() - start
        print(f"  Results ({elapsed:.3f}s):", results, "\n")


async def main() -> None:
    if not await run_checks():
        sys.exit(1)
    await live_demo()
    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        await interactive_playground()


if __name__ == "__main__":
    asyncio.run(main())
