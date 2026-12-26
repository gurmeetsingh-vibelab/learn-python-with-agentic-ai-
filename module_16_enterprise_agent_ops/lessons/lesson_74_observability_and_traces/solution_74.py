# Lesson 74 Solution: Observability & Trace Spans

from __future__ import annotations

import secrets
import time
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass


@dataclass
class SpanRecord:
    trace_id: str
    span_id: str
    parent_span_id: str | None
    name: str
    status: str = "ok"
    latency_ms: float = 0.0
    tokens: int = 0
    cost_usd: float = 0.0
    error: str | None = None


class SimpleTracer:
    def __init__(self, trace_id: str) -> None:
        self.trace_id = trace_id
        self.spans: list[SpanRecord] = []
        self._stack: list[SpanRecord] = []

    @contextmanager
    def span(self, name: str) -> Iterator[SpanRecord]:
        parent_id = self._stack[-1].span_id if self._stack else None
        record = SpanRecord(
            trace_id=self.trace_id,
            span_id=secrets.token_hex(4),
            parent_span_id=parent_id,
            name=name,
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

    def summary(self) -> dict[str, object]:
        return {
            "span_count": len(self.spans),
            "error_count": sum(1 for sp in self.spans if sp.status == "error"),
            "total_tokens": sum(sp.tokens for sp in self.spans),
            "total_cost_usd": round(sum(sp.cost_usd for sp in self.spans), 6),
        }


def count_roots(spans: list[SpanRecord]) -> int:
    return sum(1 for sp in spans if sp.parent_span_id is None)


def _run_checks() -> None:
    print("=== Lesson 74 Solution Checks ===")

    tracer = SimpleTracer("trace-ex-01")
    with tracer.span("root"):
        with tracer.span("child_ok") as sp:
            time.sleep(0.003)
            sp.tokens = 150
            sp.cost_usd = 0.0015
        try:
            with tracer.span("child_err") as err_sp:
                err_sp.tokens = 50
                err_sp.cost_usd = 0.0005
                raise ValueError("boom")
        except ValueError:
            pass

    by_name = {s.name: s for s in tracer.spans}
    assert by_name["root"].parent_span_id is None
    assert by_name["child_ok"].parent_span_id == by_name["root"].span_id
    assert by_name["child_ok"].latency_ms >= 2.0
    assert by_name["child_err"].status == "error"
    assert by_name["child_err"].error == "ValueError: boom"
    print("[PASS] Task 1: nested spans linked, timed, and error captured.")

    summary = tracer.summary()
    assert summary["span_count"] == 3
    assert summary["error_count"] == 1
    assert summary["total_tokens"] == 200
    assert abs(float(summary["total_cost_usd"]) - 0.002) < 1e-6
    print("[PASS] Task 2: summary rollup totals are exact.")

    assert count_roots(tracer.spans) == 1
    print("[PASS] Task 3: root span count is 1.")


if __name__ == "__main__":
    _run_checks()
