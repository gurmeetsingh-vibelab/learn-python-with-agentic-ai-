# Lesson 72 Exercise: Multi-Agent Orchestration
# Complete each # TODO section for HandoffPacket, VerifierAgent, and the
# pre-check max_handoffs loop guard. Run until every check prints [PASS]!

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


# --- Task 1: Narrow tool intersection (least privilege) ---
def effective_tools(
    requested: tuple[str, ...], permitted: tuple[str, ...]
) -> tuple[str, ...]:
    """Return tools present in BOTH requested and permitted, preserving requested order."""
    # TODO: Filter requested to only tools inside permitted and return as a tuple
    return ()


# --- Task 2: Independent Verifier rejecting empty or malformed evidence ---
def verify_evidence(evidence: list[str]) -> tuple[str, str]:
    """Return ('ok', msg) if evidence is non-empty and every entry contains ':'.

    Otherwise return ('rejected', reason).
    """
    # TODO: Reject empty lists, reject entries without ':', otherwise approve
    return ("todo", "not implemented")


# --- Task 3: Pre-check max_handoffs guard against A -> B -> A loops ---
def simulate_handoffs(
    transitions: dict[str, str], start: str, max_handoffs: int
) -> tuple[str, list[str], int]:
    """Follow transitions starting at `start`.

    Check `handoffs >= max_handoffs` BEFORE executing the next agent.
    Stop with ('done', visited, handoffs) if current agent has no transition,
    or ('halted_max_handoffs', visited, handoffs) when the limit is hit.
    """
    # TODO: Implement the loop with the pre-check guard
    return ("todo", [], 0)


# ================= CHECKS (do not edit below) =================
def _run_checks() -> None:
    print("=== Lesson 72 Exercise Checks ===")

    tools = effective_tools(
        ("fetch_error_logs", "delete_prod_db", "query_latency_metrics"),
        ("fetch_error_logs", "query_latency_metrics"),
    )
    if tools == ("fetch_error_logs", "query_latency_metrics"):
        print("[PASS] Task 1: least-privilege tool intersection enforced.")
    elif tools == ():
        print("[TODO] Task 1: effective_tools returned ().")
    else:
        print(f"[FAIL] Task 1: unexpected tools {tools!r}.")

    empty_res = verify_evidence([])
    bad_res = verify_evidence(["logs:svc:ok", "looks fine trust me"])
    good_res = verify_evidence(["logs:svc:503", "cost:svc:420"])
    if empty_res[0] == "todo":
        print("[TODO] Task 2: verify_evidence not implemented.")
    elif empty_res[0] == "rejected" and bad_res[0] == "rejected" and good_res[0] == "ok":
        print("[PASS] Task 2: Verifier rejected empty/malformed evidence and accepted valid.")
    else:
        print(f"[FAIL] Task 2: empty={empty_res}, bad={bad_res}, good={good_res}.")

    status1, visited1, count1 = simulate_handoffs(
        {"diagnostics": "finops", "finops": "diagnostics"}, "diagnostics", max_handoffs=3
    )
    status2, visited2, count2 = simulate_handoffs(
        {"diagnostics": "finops"}, "diagnostics", max_handoffs=4
    )
    if status1 == "todo":
        print("[TODO] Task 3: simulate_handoffs not implemented.")
    elif (
        status1 == "halted_max_handoffs"
        and count1 == 3
        and visited1 == ["diagnostics", "finops", "diagnostics"]
        and status2 == "done"
        and visited2 == ["diagnostics", "finops"]
        and count2 == 2
    ):
        print("[PASS] Task 3: pre-check max_handoffs halted ping-pong loop accurately.")
    else:
        print(
            f"[FAIL] Task 3: loop=({status1}, {visited1}, {count1}) "
            f"finite=({status2}, {visited2}, {count2})."
        )


if __name__ == "__main__":
    _run_checks()
