"""Lesson 21 Exercise: Build an Idempotent Human-in-the-Loop (HITL) Gate.

THE BIG PICTURE:
  This is Step 3 of 3 for Module 07's **MCP & HITL Ops Agent** (`project_mcp_hitl_ops_agent`).
  You are building the idempotent approval gate that guards high-risk MCP tool calls
  (Lesson 20) inside the cyclic ops graph (Lesson 19).

THE PROBLEM WE ARE SOLVING:
  When approval buttons live in Slack or a web UI, users double-click and webhooks
  retry. Enforcing `KeyError` for unknown IDs and `RuntimeError` for already-resolved
  IDs prevents double refunds or duplicate restarts.

HOW IT WORKS:
  1. `create_request()` stores a defensive copy (`dict(args)`) with `"PENDING"`.
  2. `resolve()` checks existence (`KeyError`), checks `status == "PENDING"`
     (`RuntimeError`), and records `"APPROVED"`/`"REJECTED"` plus `reviewer`.

Worked usage example (once implemented):
    >>> gate = HITLGate()
    >>> gate.create_request("req-9", "restart_service", {"service": "auth"})
    {'request_id': 'req-9', 'status': 'PENDING', 'tool': 'restart_service', 'args': {'service': 'auth'}}
    >>> gate.resolve("req-9", approved=True, reviewer="alice")
    {'request_id': 'req-9', 'status': 'APPROVED', 'tool': 'restart_service', 'args': {'service': 'auth'}, 'reviewer': 'alice'}
"""

import sys


class HITLGate:
    """In-memory approval gate enforcing one-time PENDING -> APPROVED/REJECTED transitions."""

    def __init__(self) -> None:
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
        2. Read `record = self._requests[request_id]`.
        3. If `record["status"] != "PENDING"`: raise `RuntimeError("Already resolved")`.
        4. Update `record["status"] = "APPROVED" if approved else "REJECTED"` and `record["reviewer"] = reviewer`.
        5. Return `record`.
        """
        # TODO: Implement resolve
        raise NotImplementedError("Implement resolve()")


def run_checks() -> HITLGate:
    """Self-test checks: verify HITLGate with friendly pass/fail output."""
    try:
        gate = HITLGate()
        req = gate.create_request("req-1", "issue_refund", {"amount": 250})
        assert req["status"] == "PENDING"
        print("[PASS] Check 1: create_request initialized status='PENDING'")

        resolved = gate.resolve("req-1", approved=True, reviewer="lead-eng")
        assert resolved["status"] == "APPROVED" and resolved["reviewer"] == "lead-eng"
        print("[PASS] Check 2: resolve(approved=True) recorded APPROVED + reviewer")

        try:
            gate.resolve("req-1", approved=True, reviewer="lead-eng")
            raise AssertionError("Expected RuntimeError on duplicate resolution")
        except RuntimeError:
            print("[PASS] Check 3: Idempotency guard blocked duplicate resolution")

        gate.create_request("req-2", "drop_cache", {"env": "prod"})
        rej = gate.resolve("req-2", approved=False, reviewer="sec-ops")
        assert rej["status"] == "REJECTED"
        print("[PASS] Check 4: resolve(approved=False) recorded REJECTED")
    except NotImplementedError as exc:
        print(f"[TODO] {exc} — complete the TODOs in HITLGate and re-run.")
        sys.exit(1)
    except AssertionError as exc:
        print(f"[FAIL] {exc}")
        sys.exit(1)
    print("All Lesson 21 checks passed!")
    return gate


def live_demo(gate: HITLGate) -> None:
    """Run a short Ops approval scenario using the learner's HITLGate."""
    print("\n--- LIVE SCENARIO DEMO: OPS APPROVAL GATE ---")
    pending = gate.create_request("inc-42", "restart_service", {"service": "checkout-api"})
    print("Created :", pending)
    approved = gate.resolve("inc-42", approved=True, reviewer="oncall-sre")
    print("Resolved:", approved)


def interactive_playground(gate: HITLGate) -> None:
    """Interactive playground to create and resolve approval requests."""
    print("\n--- INTERACTIVE PLAYGROUND (Enter for defaults, 'q' to quit) ---")
    seq = 100
    while True:
        try:
            svc = input("Service for restart_service [checkout-api]: ").strip()
            if svc.lower() == "q":
                break
            svc = svc or "checkout-api"
            seq += 1
            rid = f"req-{seq}"
            gate.create_request(rid, "restart_service", {"service": svc})
            choice = input(f"Approve {rid}? ([a]pprove / [r]eject) [a]: ").strip().lower()
            if choice == "q":
                break
            print("Result:", gate.resolve(rid, approved=(choice != "r"), reviewer="oncall-you"))
        except (EOFError, KeyboardInterrupt):
            print("\nExiting playground.")
            break


if __name__ == "__main__":
    gate_instance = run_checks()
    live_demo(gate_instance)
    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_playground(gate_instance)
