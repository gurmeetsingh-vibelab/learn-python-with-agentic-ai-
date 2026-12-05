"""Lesson 13 Example: async/await & Event Loops -> Non-Blocking Research Tools.

THE BIG PICTURE:
- Module 05 builds the Concurrent Research Agent (`project_concurrent_research_agent`),
  which queries multiple external sources in parallel, respects API rate limits, and
  streams live progress events to the user.
- This lesson is Step 1 of 3: Non-blocking `async`/`await` and `asyncio.gather()` fan-out.

THE PROBLEM WE ARE SOLVING:
- A research agent calling 3 external APIs sequentially (3 x 0.08s = 0.24s) wastes most
  of its turn staring at idle network sockets.
- Cooperative concurrency (`asyncio.gather`) overlaps those I/O waits on a single CPU
  thread so all 3 source lookups arrive in ~0.08s while preserving input order.

HOW IT WORKS:
1. `async def` defines a coroutine function; calling it returns a coroutine object.
2. `await asyncio.sleep(delay)` yields control back to Python's event loop so other
   scheduled coroutines can run during the wait.
3. `asyncio.gather(c1, c2, ...)` schedules all coroutines immediately, waits for all
   of them, and returns results in the exact order they were passed.
4. `if __name__ == "__main__": asyncio.run(...)` boots the event loop once at the
   synchronous boundary.

Run this file:
    python module_05_async_concurrency_and_apis/lessons/lesson_13_async_await_and_nonblocking_tools/example_13.py
"""

import asyncio  # Built-in library for event loops, coroutines, and non-blocking concurrency
import sys      # Used for sys.argv and sys.stdin.isatty() interactive-mode detection
import time     # Used here solely for time.perf_counter() high-resolution benchmarking


async def ping_research_source(source: str, delay: float) -> str:
    """Coroutine function (`async def`): calling it returns a coroutine object until awaited."""
    # `await` pauses ONLY this coroutine and hands control back to the event loop
    # so other scheduled tasks can run while the network timer counts down.
    await asyncio.sleep(delay)
    return f"{source}: ready ({delay:.2f}s)"


async def fetch_arxiv_async(topic: str) -> str:
    """Simulate a non-blocking academic paper search taking 0.08s of network wait."""
    await asyncio.sleep(0.08)
    return f"[arxiv] {topic}: 3 papers found"


async def fetch_docs_async(topic: str) -> str:
    """Simulate a non-blocking documentation index query taking 0.08s."""
    await asyncio.sleep(0.08)
    return f"[docs] {topic}: 2 API guides matched"


async def fetch_incidents_async(topic: str) -> str:
    """Simulate a non-blocking incident-log search taking 0.08s."""
    await asyncio.sleep(0.08)
    return f"[incidents] {topic}: 1 postmortem note"


async def main() -> None:
    """Top-level async entry point (`-> None` means it prints output and returns nothing)."""
    # ------------------------------------------------------------------
    # PART A: Async/Await & Gather Basics (Research Source Pings)
    # ------------------------------------------------------------------
    print("=== PART A: ASYNC / AWAIT & GATHER BASICS ===")

    # Awaiting a single coroutine: runs ping_research_source and suspends main() for 0.02s
    single = await ping_research_source("arxiv-mirror", 0.02)
    print("Single awaited probe:", single)

    # `asyncio.gather(...)` schedules both coroutines on the event loop at the same time.
    # Instead of 0.03s + 0.03s = 0.06s, both wait concurrently (~0.03s total) and return
    # results in the exact input order: ["docs-api: ready (0.03s)", "github-api: ready (0.03s)"].
    pair = await asyncio.gather(
        ping_research_source("docs-api", 0.03),
        ping_research_source("github-api", 0.03),
    )
    print("Concurrent pair:", pair, "\n")

    # ------------------------------------------------------------------
    # PART B: Parallel Research Agent Fan-Out (Step 1 of Project)
    # ------------------------------------------------------------------
    print("=== PART B: CONCURRENT RESEARCH SOURCE FAN-OUT ===")
    topic = "async rate limiting"

    # `time.perf_counter()` returns a high-resolution monotonic timestamp in seconds.
    start = time.perf_counter()

    # Fan out all 3 independent research tool calls simultaneously.
    # Each takes 0.08s of simulated I/O wait; together they finish in ~0.08s instead of 0.24s.
    observations = await asyncio.gather(
        fetch_arxiv_async(topic),
        fetch_docs_async(topic),
        fetch_incidents_async(topic),
    )
    elapsed = time.perf_counter() - start  # Wall-clock duration in seconds

    for obs in observations:
        print(" ", obs)
    # `:.3f` formats the float to 3 decimal places (e.g., 0.081s)
    print(f"3x 0.08s research calls completed together in {elapsed:.3f}s")


async def interactive_sandbox() -> None:
    """Let the learner test custom research topics with concurrent fan-out."""
    print("\n--- INTERACTIVE SANDBOX (Lesson 13) ---")
    print("Enter a research topic to query 3 sources concurrently (Enter for default, 'q' to quit).")
    while True:
        try:
            raw = input("Topic [vector caching]: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting sandbox.")
            break
        if raw.lower() == "q":
            print("Exiting sandbox.")
            break
        topic = raw or "vector caching"
        start = time.perf_counter()
        results = await asyncio.gather(
            fetch_arxiv_async(topic),
            fetch_docs_async(topic),
            fetch_incidents_async(topic),
        )
        elapsed = time.perf_counter() - start
        for item in results:
            print(" ", item)
        print(f"  Completed 3 concurrent queries in {elapsed:.3f}s\n")


# Only start the event loop when run directly (`python example_13.py`), not on import.
# `asyncio.run()` creates a fresh event loop, runs the coroutine, and closes the loop.
if __name__ == "__main__":
    asyncio.run(main())
    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        asyncio.run(interactive_sandbox())
