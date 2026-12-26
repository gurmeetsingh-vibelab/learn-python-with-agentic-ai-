"""Lesson 56 Example: create_task, asyncio.gather, and TaskGroup.

Demonstrates fan-out across 5 independent research tools with partial-failure
resilience (gather(..., return_exceptions=True)) and Python 3.11+ structured
concurrency (asyncio.TaskGroup + except*).
"""

from __future__ import annotations

import asyncio


async def run_research_tool(
    tool_name: str,
    delay_s: float = 0.02,
    error: Exception | None = None,
) -> dict[str, str]:
    """Simulate one independent research tool call."""
    try:
        await asyncio.sleep(delay_s)
        if error is not None:
            raise error
        return {"tool": tool_name, "finding": f"Verified insight from {tool_name}"}
    except asyncio.CancelledError:
        print(f"  [CANCELLED] {tool_name}")
        raise


async def demo_create_task() -> None:
    print("--- 1. asyncio.create_task() ---")
    t1 = asyncio.create_task(run_research_tool("docs", 0.01), name="docs-task")
    t2 = asyncio.create_task(run_research_tool("metrics", 0.01), name="metrics-task")
    res1 = await t1
    res2 = await t2
    print(f"  {t1.get_name()} -> {res1['finding']}")
    print(f"  {t2.get_name()} -> {res2['finding']}")


async def demo_gather_partial_failure() -> None:
    print("\n--- 2. asyncio.gather(..., return_exceptions=True) across 5 tools ---")
    raw_results = await asyncio.gather(
        run_research_tool("web_search", 0.02),
        run_research_tool("sec_filings", 0.02, error=ConnectionError("upstream 503")),
        run_research_tool("internal_wiki", 0.01),
        run_research_tool("github_issues", 0.02),
        run_research_tool("news_feed", 0.01),
        return_exceptions=True,
    )
    successes: list[dict[str, str]] = []
    errors: list[str] = []
    for item in raw_results:
        if isinstance(item, BaseException):
            errors.append(f"{type(item).__name__}: {item}")
        else:
            successes.append(item)
    print(f"  Succeeded: {len(successes)}/5 | Failed: {len(errors)}/5")
    for s in successes:
        print(f"  [OK]   {s['tool']}")
    for e in errors:
        print(f"  [WARN] {e}")


async def demo_taskgroup_structured() -> None:
    print("\n--- 3. asyncio.TaskGroup() happy path ---")
    async with asyncio.TaskGroup() as tg:
        tasks = [
            tg.create_task(run_research_tool(name, 0.01))
            for name in ("wiki", "papers", "benchmarks")
        ]
    print(f"  All {len(tasks)} tasks finished cleanly: {[t.result()['tool'] for t in tasks]}")

    print("\n--- 4. asyncio.TaskGroup() + except* on failure ---")
    try:
        async with asyncio.TaskGroup() as tg:
            tg.create_task(run_research_tool("slow_web", 0.05))
            tg.create_task(run_research_tool("bad_query", 0.01, error=ValueError("empty query")))
            tg.create_task(run_research_tool("flaky_db", 0.01, error=TimeoutError("db timeout")))
    except* ValueError as eg:
        print(f"  Caught ValueError group: {[str(e) for e in eg.exceptions]}")
    except* TimeoutError as eg:
        print(f"  Caught TimeoutError group: {[str(e) for e in eg.exceptions]}")


async def main() -> None:
    await demo_create_task()
    await demo_gather_partial_failure()
    await demo_taskgroup_structured()


if __name__ == "__main__":
    asyncio.run(main())
