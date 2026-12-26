"""Concurrent Deep-Research Agent with Structured Concurrency & Streaming.

Combines every concept from Module 12 using 100% Python stdlib:
- async/await and non-blocking I/O (Lesson 54)
- Async context manager session lifecycle & cleanup (Lesson 55)
- asyncio.TaskGroup structured concurrency & ExceptionGroup (Lesson 56)
- asyncio.Semaphore, asyncio.timeout(), and sliding-window rate limits (Lesson 57)
- Async generators, typed stream events, and SSE helpers (Lesson 58)
"""

from __future__ import annotations

import asyncio
from collections import deque
from collections.abc import AsyncIterator
from dataclasses import asdict, dataclass
import json
import time
from types import TracebackType
from typing import Literal, Protocol

EventKind = Literal["tool_start", "tool_end", "tool_error", "tool_timeout", "token", "done"]
ResultStatus = Literal["ok", "timeout", "error"]


@dataclass(frozen=True)
class SourceSpec:
    """Configuration describing one independent research source."""

    name: str
    latency_s: float = 0.015
    summary_hint: str = "verified findings"
    error_message: str | None = None


@dataclass(frozen=True)
class ResearchResult:
    """Structured outcome for a single research source."""

    source: str
    status: ResultStatus
    summary: str
    latency_ms: float
    error: str | None = None


@dataclass(frozen=True)
class ResearchEvent:
    """Immutable typed event yielded during streaming research execution."""

    kind: EventKind
    source: str
    message: str
    payload: dict[str, object]


@dataclass(frozen=True)
class ResearchReport:
    """Final aggregated report returned after all sources settle."""

    topic: str
    results: tuple[ResearchResult, ...]
    succeeded: int
    timed_out: int
    failed: int
    peak_concurrency: int
    elapsed_ms: float
    synthesis: str


class ResearchTool(Protocol):
    """Dependency-injection seam for real or simulated async research tools."""

    async def fetch(self, topic: str, spec: SourceSpec) -> str: ...


class SimulatedResearchTool:
    """Deterministic stdlib tool simulator with configurable latency and errors."""

    async def fetch(self, topic: str, spec: SourceSpec) -> str:
        await asyncio.sleep(spec.latency_s)
        if spec.error_message is not None:
            raise ConnectionError(spec.error_message)
        return f"{spec.name}: {spec.summary_hint} on '{topic}'"


class ResearchClientSession:
    """Async context manager tracking an agent run's shared resource lifecycle."""

    def __init__(self, topic: str) -> None:
        self.topic = topic
        self.is_open = False
        self.was_closed = False
        self.exit_reason = "pending"

    async def __aenter__(self) -> ResearchClientSession:
        await asyncio.sleep(0.005)
        self.is_open = True
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> bool:
        await asyncio.sleep(0.005)
        self.is_open = False
        self.was_closed = True
        self.exit_reason = "clean" if exc_type is None else exc_type.__name__
        return False


class SlidingWindowLimiter:
    """Async sliding-window rate limiter enforcing max_requests per window_s."""

    def __init__(self, max_requests: int, window_s: float) -> None:
        if max_requests < 1:
            raise ValueError("max_requests must be >= 1")
        if window_s <= 0:
            raise ValueError("window_s must be > 0")
        self.max_requests = max_requests
        self.window_s = window_s
        self._timestamps: deque[float] = deque()
        self._lock = asyncio.Lock()
        self.total_wait_s = 0.0

    async def acquire(self) -> float:
        waited = 0.0
        while True:
            async with self._lock:
                now = time.monotonic()
                while self._timestamps and now - self._timestamps[0] >= self.window_s:
                    self._timestamps.popleft()
                if len(self._timestamps) < self.max_requests:
                    self._timestamps.append(now)
                    self.total_wait_s += waited
                    return waited
                sleep_for = self.window_s - (now - self._timestamps[0])
            await asyncio.sleep(sleep_for)
            waited += sleep_for


def format_sse(event: ResearchEvent) -> str:
    """Serialize a ResearchEvent as a single Server-Sent Events data frame."""
    return f"data: {json.dumps(asdict(event))}\n\n"


def parse_sse_line(raw_line: str) -> dict[str, object] | Literal["DONE"] | None:
    """Parse one SSE line into a JSON dict, 'DONE', or None for blank/comment lines."""
    line = raw_line.strip()
    if not line or line.startswith(":") or not line.startswith("data:"):
        return None
    payload = line[5:].strip()
    if payload == "[DONE]":
        return "DONE"
    parsed = json.loads(payload)
    if not isinstance(parsed, dict):
        raise ValueError(f"Expected JSON object in SSE payload, got {type(parsed).__name__}")
    return parsed


class ConcurrentResearchAgent:
    """Runs independent research tools concurrently with limits, timeouts, and streaming."""

    def __init__(
        self,
        *,
        max_concurrency: int = 3,
        per_tool_timeout_s: float = 0.05,
        rate_limit_max_requests: int = 6,
        rate_limit_window_s: float = 0.05,
        token_delay_s: float = 0.005,
        tool: ResearchTool | None = None,
    ) -> None:
        if max_concurrency < 1:
            raise ValueError("max_concurrency must be >= 1")
        if per_tool_timeout_s <= 0:
            raise ValueError("per_tool_timeout_s must be > 0")
        self.max_concurrency = max_concurrency
        self.per_tool_timeout_s = per_tool_timeout_s
        self.rate_limit_max_requests = rate_limit_max_requests
        self.rate_limit_window_s = rate_limit_window_s
        self.token_delay_s = token_delay_s
        self.tool: ResearchTool = SimulatedResearchTool() if tool is None else tool
        self.last_session: ResearchClientSession | None = None
        self.last_report: ResearchReport | None = None

    async def stream_research(
        self, topic: str, sources: list[SourceSpec]
    ) -> AsyncIterator[ResearchEvent]:
        """Execute research concurrently and yield typed progress & synthesis events."""
        started = time.perf_counter()
        sem = asyncio.Semaphore(self.max_concurrency)
        limiter = SlidingWindowLimiter(self.rate_limit_max_requests, self.rate_limit_window_s)
        queue: asyncio.Queue[ResearchEvent | None] = asyncio.Queue()
        results_by_index: dict[int, ResearchResult] = {}
        active = 0
        peak_concurrency = 0

        async def _worker(index: int, spec: SourceSpec) -> None:
            nonlocal active, peak_concurrency
            async with sem:
                waited_s = await limiter.acquire()
                active += 1
                peak_concurrency = max(peak_concurrency, active)
                tool_start = time.perf_counter()
                await queue.put(
                    ResearchEvent(
                        kind="tool_start",
                        source=spec.name,
                        message=f"Starting {spec.name}",
                        payload={"waited_ms": round(waited_s * 1000, 1)},
                    )
                )
                try:
                    async with asyncio.timeout(self.per_tool_timeout_s):
                        summary = await self.tool.fetch(topic, spec)
                    latency_ms = round((time.perf_counter() - tool_start) * 1000, 1)
                    results_by_index[index] = ResearchResult(
                        source=spec.name,
                        status="ok",
                        summary=summary,
                        latency_ms=latency_ms,
                    )
                    await queue.put(
                        ResearchEvent(
                            kind="tool_end",
                            source=spec.name,
                            message=summary,
                            payload={"status": "ok", "latency_ms": latency_ms},
                        )
                    )
                except TimeoutError:
                    latency_ms = round((time.perf_counter() - tool_start) * 1000, 1)
                    msg = f"timed out after {self.per_tool_timeout_s * 1000:.0f} ms"
                    results_by_index[index] = ResearchResult(
                        source=spec.name,
                        status="timeout",
                        summary="",
                        latency_ms=latency_ms,
                        error=msg,
                    )
                    await queue.put(
                        ResearchEvent(
                            kind="tool_timeout",
                            source=spec.name,
                            message=f"{spec.name} {msg}",
                            payload={"status": "timeout", "latency_ms": latency_ms},
                        )
                    )
                except Exception as exc:
                    latency_ms = round((time.perf_counter() - tool_start) * 1000, 1)
                    err_text = f"{type(exc).__name__}: {exc}"
                    results_by_index[index] = ResearchResult(
                        source=spec.name,
                        status="error",
                        summary="",
                        latency_ms=latency_ms,
                        error=err_text,
                    )
                    await queue.put(
                        ResearchEvent(
                            kind="tool_error",
                            source=spec.name,
                            message=f"{spec.name} failed ({err_text})",
                            payload={"status": "error", "error": err_text, "latency_ms": latency_ms},
                        )
                    )
                finally:
                    active -= 1

        async def _coordinator() -> None:
            try:
                async with asyncio.TaskGroup() as tg:
                    for idx, spec in enumerate(sources):
                        tg.create_task(_worker(idx, spec), name=f"research-{spec.name}")
            finally:
                await queue.put(None)

        async with ResearchClientSession(topic) as session:
            self.last_session = session
            coord_task = asyncio.create_task(_coordinator(), name="research-coordinator")
            try:
                while True:
                    event = await queue.get()
                    if event is None:
                        break
                    yield event
                await coord_task
            finally:
                if not coord_task.done():
                    coord_task.cancel()
                    await asyncio.gather(coord_task, return_exceptions=True)

            ordered_results = tuple(results_by_index[i] for i in range(len(sources)))
            succeeded = sum(1 for r in ordered_results if r.status == "ok")
            timed_out = sum(1 for r in ordered_results if r.status == "timeout")
            failed = sum(1 for r in ordered_results if r.status == "error")
            synthesis = self._build_synthesis(topic, ordered_results, succeeded, timed_out, failed)

            for chunk in self._tokenize(synthesis):
                if self.token_delay_s > 0:
                    await asyncio.sleep(self.token_delay_s)
                yield ResearchEvent(
                    kind="token",
                    source="synthesizer",
                    message=chunk,
                    payload={"text": chunk},
                )

            elapsed_ms = round((time.perf_counter() - started) * 1000, 1)
            report = ResearchReport(
                topic=topic,
                results=ordered_results,
                succeeded=succeeded,
                timed_out=timed_out,
                failed=failed,
                peak_concurrency=peak_concurrency,
                elapsed_ms=elapsed_ms,
                synthesis=synthesis,
            )
            self.last_report = report
            yield ResearchEvent(
                kind="done",
                source="agent",
                message="Research complete",
                payload={
                    "succeeded": succeeded,
                    "timed_out": timed_out,
                    "failed": failed,
                    "peak_concurrency": peak_concurrency,
                    "elapsed_ms": elapsed_ms,
                    "waited_ms": round(limiter.total_wait_s * 1000, 1),
                },
            )

    async def run_research(self, topic: str, sources: list[SourceSpec]) -> ResearchReport:
        """Consume stream_research() and return the final ResearchReport."""
        async for _event in self.stream_research(topic, sources):
            pass
        assert self.last_report is not None
        return self.last_report

    async def run_strict_research(
        self, topic: str, sources: list[SourceSpec]
    ) -> list[str]:
        """Fail-fast TaskGroup mode: any tool error cancels siblings & raises ExceptionGroup."""
        async with ResearchClientSession(topic) as session:
            self.last_session = session
            async with asyncio.TaskGroup() as tg:
                tasks = [
                    tg.create_task(self.tool.fetch(topic, spec), name=f"strict-{spec.name}")
                    for spec in sources
                ]
            return [task.result() for task in tasks]

    @staticmethod
    def _build_synthesis(
        topic: str,
        results: tuple[ResearchResult, ...],
        succeeded: int,
        timed_out: int,
        failed: int,
    ) -> str:
        highlights = "; ".join(r.source for r in results if r.status == "ok") or "none"
        return (
            f"Summary for '{topic}': {succeeded}/{len(results)} sources ok "
            f"({highlights}); {timed_out} timed out; {failed} failed."
        )

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        words = text.split(" ")
        return [w + (" " if idx < len(words) - 1 else "") for idx, w in enumerate(words)]


async def main() -> None:
    agent = ConcurrentResearchAgent(
        max_concurrency=2,
        per_tool_timeout_s=0.04,
        rate_limit_max_requests=4,
        rate_limit_window_s=0.04,
        token_delay_s=0.005,
    )
    sources = [
        SourceSpec("web_search", latency_s=0.015, summary_hint="3 recent benchmarks"),
        SourceSpec("docs_index", latency_s=0.015, summary_hint="API migration notes"),
        SourceSpec("github_issues", latency_s=0.015, summary_hint="2 open latency issues"),
        SourceSpec("slow_archive", latency_s=0.12, summary_hint="historical PDFs"),
        SourceSpec("flaky_vendor", latency_s=0.015, error_message="HTTP 503 upstream"),
        SourceSpec("internal_wiki", latency_s=0.015, summary_hint="on-call runbook"),
    ]

    print("=== Concurrent Deep-Research Agent (Streaming) ===")
    tokens: list[str] = []
    async for event in agent.stream_research("Python asyncio scaling", sources):
        if event.kind == "tool_start":
            print(f"[START]   {event.source} (rate_wait={event.payload['waited_ms']} ms)")
        elif event.kind == "tool_end":
            print(f"[OK]      {event.source} ({event.payload['latency_ms']} ms)")
        elif event.kind == "tool_timeout":
            print(f"[TIMEOUT] {event.message}")
        elif event.kind == "tool_error":
            print(f"[ERROR]   {event.message}")
        elif event.kind == "token":
            tokens.append(str(event.payload["text"]))
        elif event.kind == "done":
            print(
                f"\n[DONE] ok={event.payload['succeeded']} timeout={event.payload['timed_out']} "
                f"error={event.payload['failed']} peak={event.payload['peak_concurrency']} "
                f"elapsed={event.payload['elapsed_ms']} ms"
            )

    print(f"Synthesis: {''.join(tokens)}")
    assert agent.last_session is not None
    print(f"Session closed cleanly: {agent.last_session.was_closed} ({agent.last_session.exit_reason})")


if __name__ == "__main__":
    asyncio.run(main())
