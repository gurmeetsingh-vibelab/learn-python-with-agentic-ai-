"""Lesson 13 Exercise: Build Non-Blocking Async Tool Calls.

Goal:
Practice writing `async def` functions, awaiting `asyncio.sleep()`, and running
multiple coroutines concurrently with `asyncio.gather()`.

How to solve:
1. Complete `async_lookup_service` and `gather_service_statuses`.
2. Run this file to verify:
       python module_05_async_concurrency_and_apis/lessons/lesson_13_async_await_and_nonblocking_tools/exercise_13.py
"""

import asyncio
import time


async def async_lookup_service(service_name: str, delay: float = 0.03) -> str:
    """Wait asynchronously for `delay` seconds, then return '<service_name>:healthy'."""
    # TODO: Implement async_lookup_service using `await asyncio.sleep(delay)`
    raise NotImplementedError("Implement async_lookup_service()")


async def gather_service_statuses(services: list[str]) -> list[str]:
    """Run `async_lookup_service` for every service in `services` concurrently.

    Hint: `return list(await asyncio.gather(*(async_lookup_service(s) for s in services)))`
    """
    # TODO: Implement gather_service_statuses using asyncio.gather
    raise NotImplementedError("Implement gather_service_statuses()")


async def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    single = await async_lookup_service("auth-api", delay=0.01)
    assert single == "auth-api:healthy"

    start = time.perf_counter()
    results = await gather_service_statuses(["auth", "billing", "orders", "search"])
    elapsed = time.perf_counter() - start

    assert results == ["auth:healthy", "billing:healthy", "orders:healthy", "search:healthy"]
    # 4 x 0.03s concurrently should finish well under 0.10s (sequential would be >= 0.12s)
    assert elapsed < 0.10, f"Expected concurrent execution, took {elapsed:.3f}s"
    print(f"All Lesson 13 checks passed! (4 concurrent checks took {elapsed:.3f}s)")


if __name__ == "__main__":
    asyncio.run(run_checks())
