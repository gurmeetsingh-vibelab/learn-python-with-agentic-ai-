# Lesson 72 Solution: Multi-Agent Orchestration

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class HandoffPacket:
    task_id: str
    goal: str
    from_agent: str
    to_agent: str
    allowed_tools: tuple[str, ...]
    evidence: list[str] = field(default_factory=list)
    hop_count: int = 0


def effective_tools(
    requested: tuple[str, ...], permitted: tuple[str, ...]
) -> tuple[str, ...]:
    """Return tools present in BOTH requested and permitted, preserving requested order."""
    allowed = set(permitted)
    return tuple(tool for tool in requested if tool in allowed)


def verify_evidence(evidence: list[str]) -> tuple[str, str]:
    """Return ('ok', msg) if evidence is non-empty and every entry contains ':'."""
    if not evidence:
        return ("rejected", "no supporting evidence attached")
    if any(":" not in item for item in evidence):
        return ("rejected", "malformed evidence entry missing ':'")
    return ("ok", f"verified {len(evidence)} evidence items")


def simulate_handoffs(
    transitions: dict[str, str], start: str, max_handoffs: int
) -> tuple[str, list[str], int]:
    """Follow transitions starting at `start` with a pre-check max_handoffs guard."""
    current: str | None = start
    visited: list[str] = []
    handoffs = 0

    while current is not None:
        if handoffs >= max_handoffs:
            return ("halted_max_handoffs", visited, handoffs)
        visited.append(current)
        handoffs += 1
        current = transitions.get(current)

    return ("done", visited, handoffs)


def _run_checks() -> None:
    print("=== Lesson 72 Solution Checks ===")

    tools = effective_tools(
        ("fetch_error_logs", "delete_prod_db", "query_latency_metrics"),
        ("fetch_error_logs", "query_latency_metrics"),
    )
    assert tools == ("fetch_error_logs", "query_latency_metrics")
    print("[PASS] Task 1: least-privilege tool intersection enforced.")

    assert verify_evidence([])[0] == "rejected"
    assert verify_evidence(["logs:svc:ok", "looks fine trust me"])[0] == "rejected"
    assert verify_evidence(["logs:svc:503", "cost:svc:420"])[0] == "ok"
    print("[PASS] Task 2: Verifier rejected empty/malformed evidence and accepted valid.")

    status1, visited1, count1 = simulate_handoffs(
        {"diagnostics": "finops", "finops": "diagnostics"}, "diagnostics", max_handoffs=3
    )
    status2, visited2, count2 = simulate_handoffs(
        {"diagnostics": "finops"}, "diagnostics", max_handoffs=4
    )
    assert (status1, visited1, count1) == (
        "halted_max_handoffs",
        ["diagnostics", "finops", "diagnostics"],
        3,
    )
    assert (status2, visited2, count2) == ("done", ["diagnostics", "finops"], 2)
    print("[PASS] Task 3: pre-check max_handoffs halted ping-pong loop accurately.")


if __name__ == "__main__":
    _run_checks()
