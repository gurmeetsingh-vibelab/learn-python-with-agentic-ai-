"""Lesson 74 Example: Observability & Trace Spans.

Demonstrates OpenTelemetry-style tracing using pure Python stdlib:
- trace_id / span_id / parent_span_id correlation IDs
- context-manager timing spans using time.perf_counter()
- recording latency_ms, tokens, cost_usd, status, and error details
- building nested trace trees and summary rollups
"""

from __future__ import annotations

import secrets
import time
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field


def _new_id(num_bytes: int = 4) -> str:
    return secrets.token_hex(num_bytes)


@dataclass
class SpanRecord:
    """Single timed operation inside a distributed agent trace."""

    trace_id: str
    span_id: str
    parent_span_id: str | None
    name: str
    status: str = "ok"
    latency_ms: float = 0.0
    tokens: int = 0
    cost_usd: float = 0.0
    error: str | None = None
    attributes: dict[str, object] = field(default_factory=dict)


class AgentTracer:
    """Lightweight OpenTelemetry-style span collector with nested context stack."""

    def __init__(self, trace_id: str | None = None) -> None:
        self.trace_id = trace_id or _new_id(8)
        self.spans: list[SpanRecord] = []
        self._stack: list[SpanRecord] = []

    @contextmanager
    def span(self, name: str, **attributes: object) -> Iterator[SpanRecord]:
        parent_id = self._stack[-1].span_id if self._stack else None
        record = SpanRecord(
            trace_id=self.trace_id,
            span_id=_new_id(4),
            parent_span_id=parent_id,
            name=name,
            attributes=dict(attributes),
        )
        self._stack.append(record)
        t0 = time.perf_counter()
        try:
            yield record
        except Exception as exc:
            record.status = "error"
            record.error = f"{type(exc).__name__}: {exc}"
            raise
        finally:
            record.latency_ms = round((time.perf_counter() - t0) * 1000, 3)
            self._stack.pop()
            self.spans.append(record)

    def build_tree(self) -> list[str]:
        """Render the recorded spans as an indented parent -> child tree."""
        children: dict[str | None, list[SpanRecord]] = {}
        for sp in self.spans:
            children.setdefault(sp.parent_span_id, []).append(sp)

        lines: list[str] = []

        def _walk(parent_id: str | None, depth: int) -> None:
            for node in children.get(parent_id, []):
                indent = "  " * depth
                err_part = f" error={node.error}" if node.error else ""
                lines.append(
                    f"{indent}- {node.name} [status={node.status}] "
                    f"tokens={node.tokens} cost=${node.cost_usd:.4f} "
                    f"lat={node.latency_ms:.3f}ms{err_part}"
                )
                _walk(node.span_id, depth + 1)

        _walk(None, 0)
        return lines

    def summary(self) -> dict[str, object]:
        """Aggregate trace-level KPIs (count, errors, tokens, cost, root latency)."""
        root_ms = sum(sp.latency_ms for sp in self.spans if sp.parent_span_id is None)
        return {
            "trace_id": self.trace_id,
            "span_count": len(self.spans),
            "error_count": sum(1 for sp in self.spans if sp.status == "error"),
            "total_tokens": sum(sp.tokens for sp in self.spans),
            "total_cost_usd": round(sum(sp.cost_usd for sp in self.spans), 6),
            "root_latency_ms": round(root_ms, 3),
        }


def main() -> None:
    tracer = AgentTracer(trace_id="trace-demo-0001")

    with tracer.span("supervisor.run", task_id="INC-101"):
        with tracer.span("agent.diagnostics", role="diagnostics") as diag_sp:
            time.sleep(0.005)
            diag_sp.tokens = 320
            diag_sp.cost_usd = 0.0032
            with tracer.span("tool.fetch_error_logs", service="checkout-api") as tool_sp:
                time.sleep(0.005)
                tool_sp.tokens = 80
                tool_sp.cost_usd = 0.0008

        try:
            with tracer.span("tool.query_billing_db") as bad_sp:
                bad_sp.tokens = 40
                bad_sp.cost_usd = 0.0004
                raise TimeoutError("billing replica timed out")
        except TimeoutError:
            pass

        with tracer.span("agent.verifier", role="verifier") as ver_sp:
            time.sleep(0.002)
            ver_sp.tokens = 110
            ver_sp.cost_usd = 0.0011

    print("=== Trace Tree ===")
    for line in tracer.build_tree():
        print(line)

    print("\n=== Trace Summary ===")
    print(tracer.summary())


if __name__ == "__main__":
    main()
