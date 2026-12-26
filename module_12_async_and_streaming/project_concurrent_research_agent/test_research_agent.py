"""Unit tests for ConcurrentResearchAgent using IsolatedAsyncioTestCase."""

from __future__ import annotations

import asyncio
import time
import unittest

from research_agent import (
    ConcurrentResearchAgent,
    ResearchEvent,
    SlidingWindowLimiter,
    SourceSpec,
    format_sse,
    parse_sse_line,
)


class _ConcurrencyProbeTool:
    """Fake tool that tracks active/peak concurrency and cancellation."""

    def __init__(self, delay_s: float = 0.015) -> None:
        self.delay_s = delay_s
        self.active = 0
        self.peak = 0
        self.cancelled: list[str] = []

    async def fetch(self, topic: str, spec: SourceSpec) -> str:
        self.active += 1
        self.peak = max(self.peak, self.active)
        try:
            await asyncio.sleep(spec.latency_s if spec.latency_s else self.delay_s)
            if spec.error_message is not None:
                raise ConnectionError(spec.error_message)
            return f"probe:{spec.name}:{topic}"
        except asyncio.CancelledError:
            self.cancelled.append(spec.name)
            raise
        finally:
            self.active -= 1


class TestConcurrentResearchAgent(unittest.IsolatedAsyncioTestCase):
    async def test_happy_path_all_five_sources_succeed(self) -> None:
        agent = ConcurrentResearchAgent(
            max_concurrency=3,
            per_tool_timeout_s=0.1,
            rate_limit_max_requests=10,
            rate_limit_window_s=0.05,
            token_delay_s=0.0,
        )
        sources = [SourceSpec(f"src_{i}", latency_s=0.01) for i in range(5)]
        report = await agent.run_research("agent evals", sources)

        self.assertEqual(report.succeeded, 5)
        self.assertEqual(report.timed_out, 0)
        self.assertEqual(report.failed, 0)
        self.assertEqual([r.source for r in report.results], [s.name for s in sources])
        self.assertTrue(agent.last_session is not None and agent.last_session.was_closed)
        self.assertEqual(agent.last_session.exit_reason, "clean")

    async def test_semaphore_bounds_peak_concurrency(self) -> None:
        probe = _ConcurrencyProbeTool()
        agent = ConcurrentResearchAgent(
            max_concurrency=2,
            per_tool_timeout_s=0.2,
            rate_limit_max_requests=20,
            rate_limit_window_s=0.05,
            token_delay_s=0.0,
            tool=probe,
        )
        sources = [SourceSpec(f"s{i}", latency_s=0.02) for i in range(6)]
        report = await agent.run_research("scaling", sources)

        self.assertEqual(report.succeeded, 6)
        self.assertLessEqual(probe.peak, 2)
        self.assertLessEqual(report.peak_concurrency, 2)

    async def test_timeout_and_error_isolation(self) -> None:
        agent = ConcurrentResearchAgent(
            max_concurrency=4,
            per_tool_timeout_s=0.03,
            rate_limit_max_requests=10,
            rate_limit_window_s=0.05,
            token_delay_s=0.0,
        )
        sources = [
            SourceSpec("fast_a", latency_s=0.01),
            SourceSpec("too_slow", latency_s=0.15),
            SourceSpec("broken", latency_s=0.01, error_message="503 unavailable"),
            SourceSpec("fast_b", latency_s=0.01),
        ]
        report = await agent.run_research("outage", sources)

        self.assertEqual(report.succeeded, 2)
        self.assertEqual(report.timed_out, 1)
        self.assertEqual(report.failed, 1)
        status_by_source = {r.source: r.status for r in report.results}
        self.assertEqual(
            status_by_source,
            {"fast_a": "ok", "too_slow": "timeout", "broken": "error", "fast_b": "ok"},
        )

    async def test_stream_emits_typed_lifecycle_events(self) -> None:
        agent = ConcurrentResearchAgent(
            max_concurrency=2,
            per_tool_timeout_s=0.1,
            token_delay_s=0.0,
        )
        sources = [SourceSpec("docs", latency_s=0.01), SourceSpec("wiki", latency_s=0.01)]
        events = [ev async for ev in agent.stream_research("streaming", sources)]

        kinds = [ev.kind for ev in events]
        self.assertEqual(kinds.count("tool_start"), 2)
        self.assertEqual(kinds.count("tool_end"), 2)
        self.assertGreater(kinds.count("token"), 0)
        self.assertEqual(kinds[-1], "done")
        # Every tool_start must appear before synthesis tokens start.
        first_token_idx = kinds.index("token")
        self.assertTrue(all(k in ("tool_start", "tool_end") for k in kinds[:first_token_idx]))

    async def test_sliding_window_rate_limiter_enforces_wait(self) -> None:
        limiter = SlidingWindowLimiter(max_requests=2, window_s=0.04)
        w1 = await limiter.acquire()
        w2 = await limiter.acquire()
        t0 = time.monotonic()
        w3 = await limiter.acquire()
        elapsed = time.monotonic() - t0

        self.assertEqual(w1, 0.0)
        self.assertEqual(w2, 0.0)
        self.assertGreater(w3, 0.0)
        self.assertGreaterEqual(elapsed, 0.025)

    async def test_strict_taskgroup_cancels_sibling_and_closes_session(self) -> None:
        probe = _ConcurrencyProbeTool()
        agent = ConcurrentResearchAgent(tool=probe)
        sources = [
            SourceSpec("slow_sibling", latency_s=0.2),
            SourceSpec("bad_source", latency_s=0.01, error_message="fatal 401"),
        ]
        caught_errors: list[str] = []
        try:
            await agent.run_strict_research("strict mode", sources)
        except* ConnectionError as eg:
            caught_errors = [str(exc) for exc in eg.exceptions]

        self.assertEqual(caught_errors, ["fatal 401"])
        self.assertIn("slow_sibling", probe.cancelled)
        self.assertIsNotNone(agent.last_session)
        assert agent.last_session is not None
        self.assertTrue(agent.last_session.was_closed)
        self.assertEqual(agent.last_session.exit_reason, "ExceptionGroup")

    async def test_sse_format_and_parse_roundtrip(self) -> None:
        ev = ResearchEvent(
            kind="token",
            source="synthesizer",
            message="hello ",
            payload={"text": "hello "},
        )
        frame = format_sse(ev)
        self.assertTrue(frame.startswith("data: "))
        self.assertTrue(frame.endswith("\n\n"))
        parsed = parse_sse_line(frame)
        self.assertEqual(
            parsed,
            {
                "kind": "token",
                "source": "synthesizer",
                "message": "hello ",
                "payload": {"text": "hello "},
            },
        )
        self.assertIsNone(parse_sse_line(": keep-alive"))
        self.assertIsNone(parse_sse_line("   "))
        self.assertEqual(parse_sse_line("data: [DONE]"), "DONE")

    async def test_invalid_agent_config_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            ConcurrentResearchAgent(max_concurrency=0)
        with self.assertRaises(ValueError):
            ConcurrentResearchAgent(per_tool_timeout_s=0.0)


if __name__ == "__main__":
    unittest.main()
