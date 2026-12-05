"""Lesson 24 Example: Context Managers & Metrics -> Trace Spans & Agent Evals.

WHAT WE ARE BUILDING
--------------------
1. `timed_block`: A custom `with` context manager using `@contextmanager`, `Iterator[None]`,
   `time.perf_counter()`, and `try / finally`.
2. `TraceCollector` + `Span`: An OpenTelemetry-style per-request tracer that records
   latency (`duration_ms`), token usage, USD cost, and `status="error"` on exceptions.
3. `run_eval_case`: An automated trajectory evaluator using `iter()` subsequence
   matching and a `max_steps` ceiling to produce a CI pass-rate scorecard.

WHY IT MATTERS
--------------
Without span-level traces, you cannot tell whether latency came from an LLM router or
an MCP tool, and failed steps vanish if `finally:` is missing. Without trajectory +
CI scorecard evals, prompt or model updates can silently break production workflows.

HOW IT WORKS
------------
1. `@contextmanager` turns a generator with one `yield` into a `with` block; `try /
   except Exception / raise / finally` records `status="error"` and re-throws the
   original error while still appending the `Span`.
2. `it = iter(actual_tools)` creates a forward-only cursor so `all(req in it for req in
   expected_tools)` verifies relative tool order in O(N) time while allowing extra steps.

Run this file:
    python module_08_enterprise_multi_agent_evals/lessons/lesson_24_observability_traces_and_agent_evals/example_24.py
"""

import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Iterator


@contextmanager
def timed_block(label: str) -> Iterator[None]:
    """Simple context manager measuring elapsed milliseconds.

    `Iterator[None]` indicates the generator yields no value (`yield` alone)
    when used in `with timed_block("...") as ...:`.
    """
    # `perf_counter()` is a high-resolution monotonic timer ideal for elapsed durations.
    start = time.perf_counter()
    try:
        yield  # Execution pauses here while the `with` block body runs
    finally:
        # `finally` ALWAYS runs—even if an exception occurs inside the `with` body.
        ms = (time.perf_counter() - start) * 1000
        print(f"  [Timer] {label}: {ms:.2f}ms")


@dataclass
class Span:
    """Single timed unit of work inside a request trace (OpenTelemetry pattern)."""

    name: str
    duration_ms: float
    tokens: int
    cost_usd: float
    status: str


@dataclass
class TraceCollector:
    """Collects child `Span` records for one end-to-end agent request."""

    trace_id: str
    # Per-instance fresh list (`default_factory=list`) so separate traces never share spans.
    spans: list[Span] = field(default_factory=list)

    @contextmanager
    def span(self, name: str, tokens: int = 0, cost_usd: float = 0.0) -> Iterator[None]:
        """Time a named step and record its `Span` regardless of success or failure."""
        start = time.perf_counter()
        status = "ok"
        try:
            yield
        except Exception:
            status = "error"
            raise  # Bare `raise` re-raises the original exception with its full traceback
        finally:
            ms = round((time.perf_counter() - start) * 1000, 3)
            self.spans.append(Span(name=name, duration_ms=ms, tokens=tokens, cost_usd=cost_usd, status=status))

    def summary(self) -> dict[str, object]:
        """Aggregate span count, total tokens, and rounded total USD spend."""
        return {
            "trace_id": self.trace_id,
            "span_count": len(self.spans),
            # Generator expression inside `sum(...)` totals tokens without allocating a temp list.
            "total_tokens": sum(s.tokens for s in self.spans),
            # `round(..., 6)` avoids binary float artifacts like `0.00030000000000000003`.
            "total_cost_usd": round(sum(s.cost_usd for s in self.spans), 6),
        }


def run_eval_case(name: str, expected_tools: list[str], actual_tools: list[str], max_steps: int) -> dict[str, object]:
    """Check whether required tools ran in order within `max_steps`."""
    # `iter()` creates a one-way cursor; `req in it` advances forward to find each tool in order.
    it = iter(actual_tools)
    in_order = all(req in it for req in expected_tools)
    within_budget = len(actual_tools) <= max_steps
    return {"case": name, "passed": in_order and within_budget, "steps": len(actual_tools)}


def main() -> None:
    # ------------------------------------------------------------------
    # PART A: Simple @contextmanager Timing Basics
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE CONTEXT MANAGER TIMER ===")
    with timed_block("sample_compute"):
        _ = sum(range(5000))  # `_` signals we discard the sum and only care about timing
    print()

    # ------------------------------------------------------------------
    # PART B: TraceCollector + Automated Trajectory Eval Scorecard
    # ------------------------------------------------------------------
    print("=== PART B: TRACE SPANS & CI EVAL SCORECARD ===")
    tracer = TraceCollector("trace-ops-88")
    with tracer.span("route_intent", tokens=120, cost_usd=0.0001):
        time.sleep(0.005)
    with tracer.span("mcp_read_logs", tokens=0, cost_usd=0.0):
        time.sleep(0.008)
    with tracer.span("verifier", tokens=180, cost_usd=0.0002):
        time.sleep(0.004)

    print("Trace summary:", tracer.summary())

    eval_results = [
        run_eval_case("outage_triage", ["read_logs", "read_metrics"], ["read_logs", "read_metrics"], max_steps=4),
        run_eval_case("refund_flow", ["lookup_order", "issue_refund"], ["lookup_order", "issue_refund"], max_steps=4),
        run_eval_case("excessive_loop", ["read_logs"], ["read_logs", "read_logs", "read_logs", "read_logs"], max_steps=2),
    ]
    # Generator expression inside `sum(...)` counts passing cases cleanly
    passed = sum(1 for r in eval_results if r["passed"])
    pass_rate = passed / len(eval_results)
    print("Eval cases:", eval_results)
    # `:.2%` formats a ratio (e.g. 0.6667) as a percentage (`66.67%`)
    print(f"Scorecard -> {passed}/{len(eval_results)} passed (pass_rate={pass_rate:.2%})")


if __name__ == "__main__":
    main()
