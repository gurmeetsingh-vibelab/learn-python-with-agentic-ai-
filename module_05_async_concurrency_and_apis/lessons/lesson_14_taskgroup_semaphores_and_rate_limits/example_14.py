"""Lesson 14 Example: TaskGroup, Semaphores & Timeouts -> Rate-Limited Research Tools.

THE BIG PICTURE:
- Module 05 builds the Concurrent Research Agent (`project_concurrent_research_agent`),
  which queries multiple external sources in parallel, respects API rate limits, and
  streams live progress events to the user.
- This lesson is Step 2 of 3: Structured concurrency (`asyncio.TaskGroup`), concurrency
  caps (`asyncio.Semaphore`), and per-worker fault isolation (`asyncio.timeout`).

THE PROBLEM WE ARE SOLVING:
- Unbounded `asyncio.gather()` can fire 100+ research API calls at once, triggering
  `429 Too Many Requests` bans or hanging the entire agent turn on one slow mirror.
- Combining `Semaphore` + `TaskGroup` + per-worker `asyncio.timeout` keeps throughput
  high, respects API quotas, and guarantees healthy sibling sources still succeed.

HOW IT WORKS:
1. Create ONE shared `asyncio.Semaphore(2)` and pass it to every worker.
2. `async with sem:` acquires a permit (pausing if 0 remain) and always releases it on exit.
3. `async with asyncio.timeout(timeout_s):` inside `try / except TimeoutError:` isolates
   slow calls so `TaskGroup` does not cancel healthy sibling tasks.
4. After exiting `async with asyncio.TaskGroup() as tg:`, all tasks are guaranteed done
   and `t.result()` returns results in submission order.

Run this file:
    python module_05_async_concurrency_and_apis/lessons/lesson_14_taskgroup_semaphores_and_rate_limits/example_14.py
"""

import asyncio  # Built-in TaskGroup, Semaphore, and timeout primitives
import sys      # Used for sys.argv and sys.stdin.isatty() interactive-mode detection


async def fetch_source(
    source_name: str,
    simulated_delay: float,
    sem: asyncio.Semaphore,
    timeout_s: float,
) -> str:
    """Fetch a research source under a shared concurrency cap and per-call timeout."""
    # `async with sem:` acquires 1 permit on entry (pausing if 0 permits remain)
    # and ALWAYS releases the permit on exit—even if a timeout or error occurs.
    async with sem:
        try:
            # `asyncio.timeout(timeout_s)` cancels the inner block and raises `TimeoutError`
            # if execution exceeds `timeout_s` seconds.
            async with asyncio.timeout(timeout_s):
                await asyncio.sleep(simulated_delay)
                return f"{source_name}: OK ({simulated_delay:.2f}s)"
        except TimeoutError:
            # Catching `TimeoutError` HERE (inside each worker) isolates the failure so
            # sibling tasks inside the TaskGroup keep running instead of being cancelled.
            return f"{source_name}: TIMEOUT (> {timeout_s:.2f}s)"


async def run_research_batch(
    sources: list[tuple[str, float]],
    max_concurrency: int,
    timeout_s: float,
) -> list[str]:
    """Run all `(source_name, delay)` queries under one Semaphore and TaskGroup."""
    shared_sem = asyncio.Semaphore(max_concurrency)
    # Store each `Task[str]` handle so we can read `.result()` in input order afterward
    tasks: list[asyncio.Task[str]] = []
    async with asyncio.TaskGroup() as tg:
        for name, delay in sources:  # Tuple unpacking: ("kb_docs", 0.02) -> name, delay
            tasks.append(
                tg.create_task(fetch_source(name, delay, shared_sem, timeout_s=timeout_s))
            )
    # Safe to call `t.result()` here because TaskGroup guarantees all tasks are complete
    return [t.result() for t in tasks]


async def main() -> None:
    """Run Part A (semaphore cap demo) and Part B (rate-limited research batch)."""
    # ------------------------------------------------------------------
    # PART A: Semaphore Concurrency Cap Demo (Protecting Research APIs)
    # ------------------------------------------------------------------
    print("=== PART A: SEMAPHORE CONCURRENCY CAP (MAX 2 AT ONCE) ===")
    sem_a = asyncio.Semaphore(2)  # Only 2 workers may enter `async with sem_a:` together
    active = 0
    peak_active = 0

    async def probe_source(source_name: str) -> None:
        # `nonlocal` lets this nested function rebind `active` and `peak_active`
        # from `main()`'s scope instead of creating shadow local variables.
        nonlocal active, peak_active
        async with sem_a:
            active += 1
            peak_active = max(peak_active, active)
            await asyncio.sleep(0.02)
            active -= 1
            print(f"  Completed rate-limited probe: {source_name}")

    # `asyncio.TaskGroup()` (Python 3.11+) provides structured concurrency:
    # exiting the `async with` block guarantees every created task has finished.
    async with asyncio.TaskGroup() as tg:
        for name in ["arxiv", "docs", "github", "status_api"]:
            tg.create_task(probe_source(name))
    print(f"Peak simultaneous API calls observed: {peak_active} (cap was 2)\n")

    # ------------------------------------------------------------------
    # PART B: Rate-Limited & Timeout-Isolated Research Batch (Step 2 of Project)
    # ------------------------------------------------------------------
    print("=== PART B: RATE-LIMITED RESEARCH SOURCE QUERIES ===")
    sources = [
        ("kb_docs", 0.02),
        ("incident_db", 0.03),
        ("slow_archive", 0.15),  # Exceeds 0.06s timeout -> isolated cleanly
        ("metrics_api", 0.02),
    ]
    results = await run_research_batch(sources, max_concurrency=2, timeout_s=0.06)
    for line in results:
        print(" ", line)


async def interactive_sandbox() -> None:
    """Let the learner experiment with concurrency caps and per-source timeouts."""
    print("\n--- INTERACTIVE SANDBOX (Lesson 14) ---")
    print("Test max_concurrency and timeout_s on 4 research sources (Enter for defaults, 'q' to quit).")
    sources = [("kb_docs", 0.02), ("incident_db", 0.03), ("slow_archive", 0.15), ("metrics_api", 0.02)]
    while True:
        try:
            raw_cap = input("Max concurrency [2]: ").strip()
            if raw_cap.lower() == "q":
                print("Exiting sandbox.")
                break
            raw_to = input("Timeout seconds [0.06]: ").strip()
            if raw_to.lower() == "q":
                print("Exiting sandbox.")
                break
        except (EOFError, KeyboardInterrupt):
            print("\nExiting sandbox.")
            break
        try:
            cap = int(raw_cap) if raw_cap else 2
            timeout_s = float(raw_to) if raw_to else 0.06
            if cap < 1 or timeout_s <= 0:
                print("  Please enter cap >= 1 and timeout > 0.\n")
                continue
        except ValueError:
            print("  Invalid number; try e.g. cap=2, timeout=0.06.\n")
            continue

        results = await run_research_batch(sources, max_concurrency=cap, timeout_s=timeout_s)
        for line in results:
            print(" ", line)
        print()


if __name__ == "__main__":
    asyncio.run(main())
    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        asyncio.run(interactive_sandbox())
