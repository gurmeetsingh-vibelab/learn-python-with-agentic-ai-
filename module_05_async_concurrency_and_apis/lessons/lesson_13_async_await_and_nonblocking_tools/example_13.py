"""Lesson 13 Example: async/await & Event Loops -> Non-Blocking Agent Tools.

WHAT WE ARE BUILDING:
- Part A: A minimal `async def` coroutine (`greet_after_delay`), single `await`,
  concurrent `asyncio.gather()`, and `asyncio.run()` at the script entry point.
- Part B: A parallel agent diagnostic tool fan-out that fetches logs, deploys, and
  alerts concurrently and benchmarks the wall-clock speedup with `time.perf_counter()`.

WHY IT MATTERS:
- An agent calling 3 external APIs sequentially (3 x 0.08s = 0.24s) wastes most of its
  turn staring at idle network sockets.
- Cooperative concurrency (`asyncio.gather`) overlaps those I/O waits on a single CPU
  thread so all 3 tool observations arrive in ~0.08s while preserving input order.

HOW IT WORKS:
1. `async def` defines a coroutine function; calling it returns a coroutine object.
2. `await asyncio.sleep(delay)` yields control back to Python's event loop so other
   scheduled coroutines can run during the wait.
3. `asyncio.gather(c1, c2, ...)` schedules all coroutines immediately, waits for all
   of them, and returns results in the exact order they were passed.
4. `if __name__ == "__main__": asyncio.run(main())` boots the event loop once at the
   synchronous boundary.

Run this file:
    python module_05_async_concurrency_and_apis/lessons/lesson_13_async_await_and_nonblocking_tools/example_13.py
"""

import asyncio  # Built-in library for event loops, coroutines, and non-blocking concurrency
import time     # Used here solely for time.perf_counter() high-resolution benchmarking


async def greet_after_delay(name: str, delay: float) -> str:
    """Coroutine function (`async def`): calling it returns a coroutine object until awaited."""
    # `await` pauses ONLY this coroutine and hands control back to the event loop
    # so other scheduled tasks can run while the timer counts down.
    await asyncio.sleep(delay)
    return f"Hello, {name}!"


async def fetch_logs_async(service: str) -> str:
    """Simulate a non-blocking HTTP/log-store query taking 0.08s of network wait."""
    await asyncio.sleep(0.08)
    return f"[{service}] logs: 2x HTTP 503"


async def fetch_deploys_async(service: str) -> str:
    """Simulate a non-blocking deployment history API call taking 0.08s."""
    await asyncio.sleep(0.08)
    return f"[{service}] deploy: v3.2.1 (8m ago)"


async def fetch_alerts_async(service: str) -> str:
    """Simulate a non-blocking monitoring alerts API call taking 0.08s."""
    await asyncio.sleep(0.08)
    return f"[{service}] alerts: high_error_rate"


async def main() -> None:
    """Top-level async entry point (`-> None` means it prints output and returns nothing)."""
    # ------------------------------------------------------------------
    # PART A: Simple Python Asyncio Basics
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE ASYNC / AWAIT BASICS ===")

    # Awaiting a single coroutine: runs greet_after_delay and suspends main() for 0.02s
    single = await greet_after_delay("Asha", 0.02)
    print("Single awaited result:", single)

    # `asyncio.gather(...)` schedules both coroutines on the event loop at the same time.
    # Instead of 0.03s + 0.03s = 0.06s, both wait concurrently (~0.03s total) and return
    # results in the exact input order: ["Hello, Task-1!", "Hello, Task-2!"].
    pair = await asyncio.gather(
        greet_after_delay("Task-1", 0.03),
        greet_after_delay("Task-2", 0.03),
    )
    print("Concurrent pair:", pair, "\n")

    # ------------------------------------------------------------------
    # PART B: Parallel Agent Tool Fan-Out
    # ------------------------------------------------------------------
    print("=== PART B: CONCURRENT AGENT DIAGNOSTIC TOOLS ===")

    # `time.perf_counter()` returns a high-resolution monotonic timestamp in seconds.
    start = time.perf_counter()

    # Fan out all 3 independent diagnostic tool calls simultaneously.
    # Each takes 0.08s of simulated I/O wait; together they finish in ~0.08s instead of 0.24s.
    observations = await asyncio.gather(
        fetch_logs_async("checkout-api"),
        fetch_deploys_async("checkout-api"),
        fetch_alerts_async("checkout-api"),
    )
    elapsed = time.perf_counter() - start  # Wall-clock duration in seconds

    for obs in observations:
        print(" ", obs)
    # `:.3f` formats the float to 3 decimal places (e.g., 0.081s)
    print(f"3x 0.08s I/O tools completed together in {elapsed:.3f}s")


# Only start the event loop when run directly (`python example_13.py`), not on import.
# `asyncio.run()` creates a fresh event loop, runs `main()` to completion, and closes the loop.
if __name__ == "__main__":
    asyncio.run(main())
