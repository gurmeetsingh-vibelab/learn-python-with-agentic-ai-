"""Lesson 54 Example: Sync vs. Async & Event Loops.

Compares blocking sequential tool calls against non-blocking async tool calls
using only the Python standard library.
"""

from __future__ import annotations

import asyncio
import inspect
import time


def sync_fetch_tool(tool_name: str, query: str, latency_s: float = 0.03) -> dict[str, object]:
    """Simulate a blocking I/O tool call (e.g., synchronous HTTP request)."""
    time.sleep(latency_s)
    return {
        "tool": tool_name,
        "query": query,
        "summary": f"{tool_name} result for '{query}'",
    }


def run_tools_sync(query: str, tool_names: list[str], latency_s: float = 0.03) -> tuple[list[dict[str, object]], float]:
    """Run independent tools one after another, blocking on each call."""
    started = time.perf_counter()
    results = [sync_fetch_tool(name, query, latency_s) for name in tool_names]
    elapsed_ms = (time.perf_counter() - started) * 1000
    return results, elapsed_ms


async def async_fetch_tool(tool_name: str, query: str, latency_s: float = 0.03) -> dict[str, object]:
    """Simulate a non-blocking I/O tool call that yields control while waiting."""
    await asyncio.sleep(latency_s)
    return {
        "tool": tool_name,
        "query": query,
        "summary": f"{tool_name} result for '{query}'",
    }


async def run_tools_async(query: str, tool_names: list[str], latency_s: float = 0.03) -> tuple[list[dict[str, object]], float]:
    """Run independent async tools concurrently on a single event loop."""
    started = time.perf_counter()
    results = await asyncio.gather(
        *(async_fetch_tool(name, query, latency_s) for name in tool_names)
    )
    elapsed_ms = (time.perf_counter() - started) * 1000
    return list(results), elapsed_ms


async def main() -> None:
    query = "API latency spike"
    tools = ["search_docs", "fetch_status", "query_metrics", "check_tickets"]

    # 1. Inspect what calling an async def returns BEFORE awaiting it.
    unawaited = async_fetch_tool("preview", query, latency_s=0.01)
    print(f"Calling async def gives: {type(unawaited).__name__}")
    print(f"Is coroutine object?     {inspect.iscoroutine(unawaited)}")
    # Clean up the unawaited coroutine so Python does not emit a RuntimeWarning.
    unawaited.close()

    # 2. Run the 4 independent tools synchronously (blocks one by one).
    sync_results, sync_ms = run_tools_sync(query, tools, latency_s=0.03)
    print(f"\nSync sequential ({len(sync_results)} tools): {sync_ms:.1f} ms")

    # 3. Run the same 4 tools asynchronously (overlaps wait time).
    async_results, async_ms = await run_tools_async(query, tools, latency_s=0.03)
    print(f"Async concurrent ({len(async_results)} tools): {async_ms:.1f} ms")
    print(f"Speedup ratio: {sync_ms / async_ms:.2f}x faster")

    print("\nCollected observations:")
    for item in async_results:
        print(f"  - [{item['tool']}] {item['summary']}")


if __name__ == "__main__":
    asyncio.run(main())
