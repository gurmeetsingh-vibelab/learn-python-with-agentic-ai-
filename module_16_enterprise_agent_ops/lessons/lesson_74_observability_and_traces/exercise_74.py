# Lesson 74 Exercise: Observability & Trace Spans
# Complete each # TODO section and run until every check prints [PASS]!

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

    # --- Task 1: Context-manager timing span with parent/child linking ---
    @contextmanager
    def span(self, name: str) -> Iterator[SpanRecord]:
        """Link parent_span_id from _stack, measure latency_ms with perf_counter,
        record errors without swallowing exceptions, and append on exit.
        """
        # TODO: Replace this stub with real stack + timing + error recording
        dummy = SpanRecord(self.trace_id, "todo", None, name)
        yield dummy

    # --- Task 2: Summary rollup ---
    def summary(self) -> dict[str, object]:
        """Return span_count, error_count, total_tokens, and total_cost_usd."""
        # TODO: Compute rollup totals from self.spans
        return {}


# --- Task 3: Parent-child tree count by depth ---
def count_roots(spans: list[SpanRecord]) -> int:
    """Return how many spans have parent_span_id is None."""
    # TODO: Count root spans
    return -1


# ================= CHECKS (do not edit below) =================
def _run_checks() -> None:
    print("=== Lesson 74 Exercise Checks ===")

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

    if not tracer.spans:
        print("[TODO] Task 1: SimpleTracer.span did not record any spans.")
    else:
        by_name = {s.name: s for s in tracer.spans}
        root = by_name["root"]
        child_ok = by_name["child_ok"]
        child_err = by_name["child_err"]
        if (
            root.parent_span_id is None
            and child_ok.parent_span_id == root.span_id
            and child_ok.latency_ms >= 2.0
            and child_err.status == "error"
            and child_err.error == "ValueError: boom"
            and root.status == "ok"
        ):
            print("[PASS] Task 1: nested spans linked, timed, and error captured.")
        else:
            print(f"[FAIL] Task 1: spans={tracer.spans!r}.")

    summary = tracer.summary()
    if summary == {}:
        print("[TODO] Task 2: summary returned {}.")
    elif (
        summary.get("span_count") == 3
        and summary.get("error_count") == 1
        and summary.get("total_tokens") == 200
        and abs(float(summary.get("total_cost_usd", 0.0)) - 0.002) < 1e-6
    ):
        print("[PASS] Task 2: summary rollup totals are exact.")
    else:
        print(f"[FAIL] Task 2: summary={summary!r}.")

    roots = count_roots(tracer.spans)
    if roots == -1:
        print("[TODO] Task 3: count_roots returned -1.")
    elif tracer.spans and roots == 1:
        print("[PASS] Task 3: root span count is 1.")
    else:
        print(f"[FAIL] Task 3: roots={roots!r}.")


if __name__ == "__main__":
    _run_checks()
