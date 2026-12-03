"""Lesson 21 Exercise: Build an Idempotent Human-in-the-Loop (HITL) Gate.

Goal:
Practice managing approval states ('PENDING', 'APPROVED', 'REJECTED') and
preventing duplicate resolution of already-processed requests.

How to solve:
1. Complete `HITLGate` (`create_request` and `resolve`).
2. Run this file to verify:
       python module_07_graphs_mcp_and_hitl/lessons/lesson_21_human_in_the_loop_interrupts_and_resume/exercise_21.py
"""


class HITLGate:
    def __init__(self) -> None:
        self._requests: dict[str, dict[str, object]] = {}

    def create_request(self, request_id: str, tool_name: str, args: dict[str, object]) -> dict[str, object]:
        """Store a new request with status='PENDING' and return the stored record."""
        # TODO: Save {"request_id": request_id, "status": "PENDING", "tool": tool_name, "args": dict(args)}
        raise NotImplementedError("Implement create_request()")

    def resolve(self, request_id: str, approved: bool, reviewer: str) -> dict[str, object]:
        """Approve or reject a PENDING request.

        Step-by-step hints:
        1. If `request_id not in self._requests`: raise `KeyError(request_id)`.
        2. Read `record = self._requests[request_id]`.
        3. If `record["status"] != "PENDING"`: raise `RuntimeError("Already resolved")`.
        4. Update `record["status"] = "APPROVED" if approved else "REJECTED"` and `record["reviewer"] = reviewer`.
        5. Return `record`.
        """
        # TODO: Implement resolve
        raise NotImplementedError("Implement resolve()")


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    gate = HITLGate()
    req = gate.create_request("req-1", "issue_refund", {"amount": 250})
    assert req["status"] == "PENDING"

    resolved = gate.resolve("req-1", approved=True, reviewer="lead-eng")
    assert resolved["status"] == "APPROVED"
    assert resolved["reviewer"] == "lead-eng"

    try:
        gate.resolve("req-1", approved=True, reviewer="lead-eng")
        raise AssertionError("Expected RuntimeError on duplicate resolution")
    except RuntimeError:
        pass

    gate.create_request("req-2", "drop_cache", {"env": "prod"})
    rej = gate.resolve("req-2", approved=False, reviewer="sec-ops")
    assert rej["status"] == "REJECTED"
    print("All Lesson 21 checks passed!")


if __name__ == "__main__":
    run_checks()
