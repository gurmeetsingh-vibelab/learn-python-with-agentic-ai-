"""Async unit tests for Module 05 Concurrent Deep-Research Agent."""

import asyncio
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import research_agent


class TestConcurrentResearchAgent(unittest.IsolatedAsyncioTestCase):
    async def test_respects_semaphore_concurrency_cap(self) -> None:
        active = 0
        peak = 0

        async def tracking_fetcher(src: research_agent.ResearchSource, topic: str) -> str:
            nonlocal active, peak
            active += 1
            peak = max(peak, active)
            await asyncio.sleep(src.delay_s)
            active -= 1
            return f"[{src.name}] {src.finding}"

        sources = [research_agent.ResearchSource(f"src_{i}", 0.02, f"fact {i}") for i in range(5)]
        brief = await research_agent.run_research_brief(
            "MCP", sources, max_concurrency=2, timeout_s=0.20, fetcher=tracking_fetcher
        )
        self.assertLessEqual(peak, 2)
        self.assertEqual(len(brief["findings"]), 5)  # type: ignore[arg-type]

    async def test_timeout_isolated_from_healthy_sources(self) -> None:
        sources = [
            research_agent.ResearchSource("fast_a", 0.01, "ok A"),
            research_agent.ResearchSource("hung_b", 0.12, "never arrives"),
            research_agent.ResearchSource("fast_c", 0.01, "ok C"),
        ]
        brief = await research_agent.run_research_brief("RAG", sources, max_concurrency=3, timeout_s=0.05)
        self.assertEqual(len(brief["findings"]), 2)  # type: ignore[arg-type]
        self.assertEqual(brief["failed_sources"], ["hung_b:timeout"])

    async def test_deduplicates_identical_findings_and_streams_plan_and_done(self) -> None:
        sources = [
            research_agent.ResearchSource("same", 0.01, "duplicate fact"),
            research_agent.ResearchSource("same", 0.01, "duplicate fact"),
        ]
        events = [
            ev
            async for ev in research_agent.stream_deep_research(
                "Evals", sources, max_concurrency=2, timeout_s=0.10
            )
        ]
        self.assertEqual(events[0]["event"], "plan")
        self.assertEqual(events[-1]["event"], "done")

        brief = await research_agent.run_research_brief("Evals", sources, max_concurrency=2, timeout_s=0.10)
        self.assertEqual(len(brief["findings"]), 1)  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
