"""Module 05 Project: Concurrent Deep-Research Agent with Rate Limiting & Streaming.

WHAT WE ARE BUILDING:
- `query_source_isolated`: A fault-isolated worker that acquires a shared
  `asyncio.Semaphore` permit, enforces `asyncio.timeout(timeout_s)`, and turns
  timeouts or errors into structured status dicts instead of crashing siblings.
- `stream_deep_research`: An `async def ... yield` generator combining `TaskGroup`
  and `asyncio.Queue` to stream `plan`, `source_result`, and `done` events live.
- `run_research_brief`: An `async for` consumer that deduplicates `ok` findings and
  reports `failed_sources` in a single summary dictionary.

WHY IT MATTERS:
- Real research agents fan out across many external APIs/mirrors at once. Without a
  semaphore you hit `429` rate limits; without per-worker `try / except`, one hung
  mirror cancels every healthy source in the `TaskGroup`; without streaming, the UI
  freezes until the slowest source finishes.

HOW IT WORKS:
1. `stream_deep_research` yields `"plan"`, creates one `Semaphore(max_concurrency)`
   and an `asyncio.Queue`, and spawns one `TaskGroup` worker per `ResearchSource`.
2. Each worker puts its result dict into `queue` immediately upon completion.
3. The main loop pulls `len(sources)` items from `queue.get()` and yields each
   `{"event": "source_result", **result}` event as soon as it arrives.
"""

import asyncio
from dataclasses import dataclass
from typing import AsyncIterator, Awaitable, Callable


@dataclass
class ResearchSource:
    name: str
    delay_s: float
    finding: str


SourceFetcher = Callable[[ResearchSource, str], Awaitable[str]]


async def default_fetcher(source: ResearchSource, topic: str) -> str:
    """Simulated async HTTP/search source lookup."""
    await asyncio.sleep(source.delay_s)
    return f"[{source.name}] ({topic}) {source.finding}"


async def query_source_isolated(
    source: ResearchSource,
    topic: str,
    sem: asyncio.Semaphore,
    timeout_s: float,
    fetcher: SourceFetcher,
) -> dict[str, str]:
    """Query one source under a shared semaphore and timeout without failing siblings."""
    # `async with sem:` caps simultaneous active requests at `max_concurrency`.
    # Placing `asyncio.timeout` INSIDE `sem` ensures the timeout measures actual
    # fetch time rather than time spent waiting in the semaphore queue.
    async with sem:
        try:
            async with asyncio.timeout(timeout_s):
                content = await fetcher(source, topic)
                return {"source": source.name, "status": "ok", "content": content}
        except TimeoutError:
            # Isolate timeout locally so `TaskGroup` does NOT cancel healthy siblings.
            return {
                "source": source.name,
                "status": "timeout",
                "content": f"Timed out after {timeout_s:.2f}s",
            }
        except Exception as exc:
            return {
                "source": source.name,
                "status": "error",
                "content": f"{type(exc).__name__}: {exc}",
            }


async def stream_deep_research(
    topic: str,
    sources: list[ResearchSource],
    max_concurrency: int = 2,
    timeout_s: float = 0.08,
    fetcher: SourceFetcher | None = None,
) -> AsyncIterator[dict[str, object]]:
    """Stream progress events while running concurrent rate-limited source queries."""
    active_fetcher = fetcher or default_fetcher
    sem = asyncio.Semaphore(max_concurrency)

    yield {"event": "plan", "topic": topic, "source_count": len(sources), "max_concurrency": max_concurrency}

    # `asyncio.Queue` lets workers push results the instant they finish so we can
    # stream `source_result` events in real time without waiting for the slowest source.
    queue: asyncio.Queue[dict[str, str]] = asyncio.Queue()

    async def worker(src: ResearchSource) -> None:
        res = await query_source_isolated(src, topic, sem, timeout_s, active_fetcher)
        await queue.put(res)

    async with asyncio.TaskGroup() as tg:
        for src in sources:
            tg.create_task(worker(src))

        # Stream each source result as soon as it finishes; `**result` unpacks its keys
        for _ in sources:
            result = await queue.get()
            yield {"event": "source_result", **result}

    yield {"event": "done", "topic": topic}


async def run_research_brief(
    topic: str,
    sources: list[ResearchSource],
    max_concurrency: int = 2,
    timeout_s: float = 0.08,
    fetcher: SourceFetcher | None = None,
) -> dict[str, object]:
    """Consume streamed research events and return a deduplicated final brief."""
    events: list[dict[str, object]] = []
    seen_findings: set[str] = set()
    ok_findings: list[str] = []
    failed_sources: list[str] = []

    async for ev in stream_deep_research(
        topic=topic,
        sources=sources,
        max_concurrency=max_concurrency,
        timeout_s=timeout_s,
        fetcher=fetcher,
    ):
        events.append(ev)
        if ev["event"] == "source_result":
            if ev["status"] == "ok":
                text = str(ev["content"])
                if text not in seen_findings:
                    seen_findings.add(text)
                    ok_findings.append(text)
            else:
                failed_sources.append(f"{ev['source']}:{ev['status']}")

    return {
        "topic": topic,
        "findings": ok_findings,
        "failed_sources": failed_sources,
        "event_count": len(events),
    }


async def main() -> None:
    sources = [
        ResearchSource("arxiv", 0.03, "MCP decouples tool servers from agent state graphs."),
        ResearchSource("eng_blog", 0.03, "Use trajectory evals + LLM-as-judge for CI."),
        ResearchSource("slow_mirror", 0.15, "Stale cache"),  # Will time out cleanly
        ResearchSource("internal_kb", 0.02, "Use SQLite checkpoints for HITL resume."),
    ]

    print("=== STREAMING CONCURRENT DEEP RESEARCH ===")
    async for ev in stream_deep_research("Enterprise Agent Architecture", sources, max_concurrency=2, timeout_s=0.07):
        print(" ", ev)

    brief = await run_research_brief("Enterprise Agent Architecture", sources, max_concurrency=2, timeout_s=0.07)
    print("\n=== FINAL SYNTHESIZED BRIEF ===")
    print("Findings:", len(brief["findings"]))  # type: ignore[arg-type]
    print("Failed/Timed-out:", brief["failed_sources"])


if __name__ == "__main__":
    asyncio.run(main())
