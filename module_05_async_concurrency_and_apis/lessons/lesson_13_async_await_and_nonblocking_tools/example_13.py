"""Lesson 13 Example: async/await & Event Loops -> Non-Blocking Agent Tools.

Run this file:
    python module_05_async_concurrency_and_apis/lessons/lesson_13_async_await_and_nonblocking_tools/example_13.py
"""

import asyncio
import time


async def greet_after_delay(name: str, delay: float) -> str:
    await asyncio.sleep(delay)  # Non-blocking wait
    return f"Hello, {name}!"


async def fetch_logs_async(service: str) -> str:
    await asyncio.sleep(0.08)
    return f"[{service}] logs: 2x HTTP 503"


async def fetch_deploys_async(service: str) -> str:
    await asyncio.sleep(0.08)
    return f"[{service}] deploy: v3.2.1 (8m ago)"


async def fetch_alerts_async(service: str) -> str:
    await asyncio.sleep(0.08)
    return f"[{service}] alerts: high_error_rate"


async def main() -> None:
    # ------------------------------------------------------------------
    # PART A: Simple Python Asyncio Basics
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE ASYNC / AWAIT BASICS ===")
    single = await greet_after_delay("Asha", 0.02)
    print("Single awaited result:", single)

    pair = await asyncio.gather(
        greet_after_delay("Task-1", 0.03),
        greet_after_delay("Task-2", 0.03),
    )
    print("Concurrent pair:", pair, "\n")

    # ------------------------------------------------------------------
    # PART B: Parallel Agent Tool Fan-Out
    # ------------------------------------------------------------------
    print("=== PART B: CONCURRENT AGENT DIAGNOSTIC TOOLS ===")
    start = time.perf_counter()
    observations = await asyncio.gather(
        fetch_logs_async("checkout-api"),
        fetch_deploys_async("checkout-api"),
        fetch_alerts_async("checkout-api"),
    )
    elapsed = time.perf_counter() - start

    for obs in observations:
        print(" ", obs)
    print(f"3x 0.08s I/O tools completed together in {elapsed:.3f}s")


if __name__ == "__main__":
    asyncio.run(main())
