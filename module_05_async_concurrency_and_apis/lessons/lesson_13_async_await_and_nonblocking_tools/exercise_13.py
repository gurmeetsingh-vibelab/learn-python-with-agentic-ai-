"""Lesson 13 Exercise: Build Non-Blocking Async Tool Calls.

Goal:
Practice writing `async def` coroutine functions, yielding control with `await asyncio.sleep()`,
and fanning out multiple coroutines concurrently using `asyncio.gather()` and `*` unpacking.

How to solve:
1. Replace `raise NotImplementedError(...)` inside each function with your implementation
   (`NotImplementedError` is Python's standard placeholder error for unfinished tasks).
2. Run this file to verify your code against the built-in `assert` self-checks:
       python module_05_async_concurrency_and_apis/lessons/lesson_13_async_await_and_nonblocking_tools/exercise_13.py
"""

import asyncio
import time


async def async_lookup_service(service_name: str, delay: float = 0.03) -> str:
    """Wait asynchronously for `delay` seconds, then return '<service_name>:healthy'.

    Parameters:
    - `service_name: str`: Name of the microservice to check (e.g. `"auth-api"`).
    - `delay: float = 0.03`: Optional non-blocking wait in seconds (defaults to `0.03`
      if the caller omits `delay`).

    Worked Examples:
    - `await async_lookup_service("auth-api", delay=0.01)` -> `"auth-api:healthy"`
    - `await async_lookup_service("billing")` (uses default `delay=0.03`) -> `"billing:healthy"`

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
    2. Unpack those coroutines as separate positional arguments into `asyncio.gather(...)`
       using the `*` operator:
       `results = await asyncio.gather(*(async_lookup_service(s) for s in services))`
       (Passing a generator/list directly without `*` fails because `gather` expects
       `gather(coro1, coro2, ...)`, not a single collection!)
    3. Convert `results` with `list(results)` and `return` it so the return type matches `list[str]`.
    """
    # TODO: Implement gather_service_statuses using asyncio.gather
    raise NotImplementedError("Implement gather_service_statuses()")


async def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    # Check 1: Single coroutine call with explicit keyword argument `delay=0.01`
    single = await async_lookup_service("auth-api", delay=0.01)
    assert single == "auth-api:healthy", f"Expected 'auth-api:healthy', got {single!r}"

    # Check 2: Concurrent fan-out of 4 services + wall-clock timing verification
    start = time.perf_counter()
    results = await gather_service_statuses(["auth", "billing", "orders", "search"])
    elapsed = time.perf_counter() - start

    expected = ["auth:healthy", "billing:healthy", "orders:healthy", "search:healthy"]
    assert results == expected, f"Expected {expected}, got {results}"
    # 4 x 0.03s concurrently should finish well under 0.10s (sequential would be >= 0.12s)
    assert elapsed < 0.10, f"Expected concurrent execution (< 0.10s), took {elapsed:.3f}s"
    print(f"All Lesson 13 checks passed! (4 concurrent checks took {elapsed:.3f}s)")


if __name__ == "__main__":
    asyncio.run(run_checks())
