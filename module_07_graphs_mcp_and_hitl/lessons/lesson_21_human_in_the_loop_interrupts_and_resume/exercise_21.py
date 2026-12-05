"""Lesson 21 Exercise: Build an Idempotent Human-in-the-Loop (HITL) Gate.

WHAT WE ARE BUILDING:
  An in-memory `HITLGate` state machine managing `PENDING -> APPROVED` and
  `PENDING -> REJECTED` transitions with audit attribution (`reviewer`) and an
  idempotency guard.

WHY IT MATTERS:
  When approval buttons live in Slack or a web UI, users double-click and
  webhooks retry. Enforcing `KeyError` for unknown IDs and `RuntimeError` for
  already-resolved IDs prevents double refunds or duplicate restarts.

HOW IT WORKS:
  1. `create_request()` stores a defensive copy (`dict(args)`) with `"PENDING"`.
  2. `resolve()` checks existence (`KeyError`), checks `status == "PENDING"`
     (`RuntimeError`), and records `"APPROVED"`/`"REJECTED"` plus `reviewer`.

How to solve:
1. Complete `HITLGate` (`create_request` and `resolve`).
2. Run this file to verify:
       python module_07_graphs_mcp_and_hitl/lessons/lesson_21_human_in_the_loop_interrupts_and_resume/exercise_21.py

Worked usage example (once implemented):
    >>> gate = HITLGate()
    >>> gate.create_request("req-9", "restart_service", {"service": "auth"})
    {'request_id': 'req-9', 'status': 'PENDING', 'tool': 'restart_service', 'args': {'service': 'auth'}}
    >>> gate.resolve("req-9", approved=True, reviewer="alice")
    {'request_id': 'req-9', 'status': 'APPROVED', 'tool': 'restart_service', 'args': {'service': 'auth'}, 'reviewer': 'alice'}
"""


class HITLGate:
    """In-memory approval gate enforcing one-time PENDING -> APPROVED/REJECTED transitions."""

    def __init__(self) -> None:
        # Maps `request_id` -> approval record dict.
        self._requests: dict[str, dict[str, object]] = {}

    def create_request(self, request_id: str, tool_name: str, args: dict[str, object]) -> dict[str, object]:
        """Store a new request with status='PENDING' and return the stored record.

        Hints:
        1. Build `record = {"request_id": request_id, "status": "PENDING", "tool": tool_name, "args": dict(args)}`.
           (`dict(args)` makes a defensive shallow copy so caller edits don't mutate stored args.)
        2. Save `self._requests[request_id] = record` and return `record`.
        """
        # TODO: Save {"request_id": request_id, "status": "PENDING", "tool": tool_name, "args": dict(args)}
        raise NotImplementedError("Implement create_request()")

    def resolve(self, request_id: str, approved: bool, reviewer: str) -> dict[str, object]:
        """Approve or reject a PENDING request.

        Step-by-step hints:
        1. If `request_id not in self._requests`: raise `KeyError(request_id)`.
           (Missing request IDs are lookup failures -> KeyError.)
        2. Read `record = self._requests[request_id]`.
        3. If `record["status"] != "PENDING"`: raise `RuntimeError("Already resolved")`.
           (Idempotency guard: blocks double-clicks / duplicate approval calls.)
        4. Update `record["status"] = "APPROVED" if approved else "REJECTED"` and `record["reviewer"] = reviewer`.
           (Audit trail: always record who approved or rejected the action.)
        5. Return `record`.
        """
        # TODO: Implement resolve
        raise NotImplementedError("Implement resolve()")


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    gate = HITLGate()
    # Check 1: New requests always start in `"PENDING"`.
    req = gate.create_request("req-1", "issue_refund", {"amount": 250})
    assert req["status"] == "PENDING"

    # Check 2: Approving transitions status to `"APPROVED"` and records `reviewer`.
    resolved = gate.resolve("req-1", approved=True, reviewer="lead-eng")
    assert resolved["status"] == "APPROVED"
    assert resolved["reviewer"] == "lead-eng"

    # Check 3: Idempotency guard must raise `RuntimeError` if resolved a second time.
    try:
        gate.resolve("req-1", approved=True, reviewer="lead-eng")
        raise AssertionError("Expected RuntimeError on duplicate resolution")
    except RuntimeError:
        pass  # Expected: `"APPROVED"` cannot transition again

    # Check 4: Rejecting a pending request transitions status to `"REJECTED"`.
    gate.create_request("req-2", "drop_cache", {"env": "prod"})
    rej = gate.resolve("req-2", approved=False, reviewer="sec-ops")
    assert rej["status"] == "REJECTED"
    print("All Lesson 21 checks passed!")


if __name__ == "__main__":
    run_checks()
