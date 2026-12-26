# Lesson 71 Exercise: Human-in-the-Loop (HITL) Approvals
# Complete each # TODO section to classify tool risk, queue interrupts, and block double-resumes.
# Run this file until every check at the bottom prints [PASS]!

from __future__ import annotations

from dataclasses import dataclass
from typing import Any
import uuid

READ_ONLY_TOOLS = {"get_ticket", "list_services", "read_logs"}
DESTRUCTIVE_TOOLS = {"drop_table", "deploy_prod", "delete_user"}


class DoubleResumeError(RuntimeError):
    """Raised when a resume token is resolved more than once."""


@dataclass(frozen=True)
class PendingAction:
    resume_token: str
    tool_name: str
    arguments: dict[str, Any]
    risk_level: str


# --- Task 1: Classify tool risk (fail-safe default = 'destructive') ---
def classify_tool_risk(tool_name: str) -> str:
    """Return 'read_only', 'destructive', or 'write' (unknown tools fail safe as 'destructive')."""
    # TODO: Return 'read_only' for READ_ONLY_TOOLS, 'destructive' for DESTRUCTIVE_TOOLS or unknown,
    #       and 'write' for known write tools like 'issue_refund' / 'update_ticket'.
    return "todo"


# --- Task 2 & 3: Queue interrupts and enforce single-use resume tokens ---
class MiniApprovalQueue:
    def __init__(self) -> None:
        self.pending: dict[str, PendingAction] = {}
        self.audit_log: list[dict[str, str]] = []
        self._used_tokens: set[str] = set()

    def pause_for_approval(self, tool_name: str, arguments: dict[str, Any]) -> PendingAction:
        """Create a PendingAction with a unique uuid4 resume_token and store it in self.pending."""
        # TODO: Generate a unique token with uuid.uuid4().hex, store PendingAction, return it.
        return PendingAction(resume_token="", tool_name=tool_name, arguments=arguments, risk_level="todo")

    def decide(self, resume_token: str, approved: bool, reviewer: str) -> dict[str, str]:
        """Resolve a pending token once, append to audit_log, and block double-resume."""
        # TODO:
        # 1. If resume_token in self._used_tokens: raise DoubleResumeError.
        # 2. Pop from self.pending (raise KeyError if missing).
        # 3. Record status ('approved' or 'rejected'), mark token used, append to self.audit_log.
        # 4. Return the audit dict.
        return {}


# ================= CHECKS (do not edit below) =================
def _run_checks() -> None:
    print("=== Lesson 71 Exercise Checks ===")

    r1 = classify_tool_risk("get_ticket")
    r2 = classify_tool_risk("issue_refund")
    r3 = classify_tool_risk("deploy_prod")
    r4 = classify_tool_risk("unknown_shell_exec")
    if r1 == "todo":
        print("[TODO] Task 1: classify_tool_risk not implemented.")
    elif (r1, r2, r3, r4) == ("read_only", "write", "destructive", "destructive"):
        print("[PASS] Task 1: classify_tool_risk handled read_only, write, destructive, and unknown.")
    else:
        print(f"[FAIL] Task 1: got {(r1, r2, r3, r4)!r}")

    q = MiniApprovalQueue()
    p1 = q.pause_for_approval("issue_refund", {"amount": 99})
    p2 = q.pause_for_approval("deploy_prod", {"env": "prod"})
    if p1.resume_token == "":
        print("[TODO] Task 2: pause_for_approval returned empty token.")
    elif p1.resume_token != p2.resume_token and len(q.pending) == 2:
        print("[PASS] Task 2: pause_for_approval generated unique tokens and queued actions.")
    else:
        print(f"[FAIL] Task 2: p1={p1}, p2={p2}, pending={len(q.pending)}")

    if p1.resume_token:
        rec = q.decide(p1.resume_token, approved=True, reviewer="ops_lead")
        if rec == {}:
            print("[TODO] Task 3: decide returned empty dict.")
        else:
            blocked = False
            try:
                q.decide(p1.resume_token, approved=False, reviewer="ops_lead")
            except DoubleResumeError:
                blocked = True
            if (
                rec.get("status") == "approved"
                and rec.get("reviewer") == "ops_lead"
                and len(q.audit_log) == 1
                and blocked
            ):
                print("[PASS] Task 3: decide logged audit record and blocked double-resume.")
            else:
                print(f"[FAIL] Task 3: rec={rec}, blocked={blocked}, log={q.audit_log}")


if __name__ == "__main__":
    _run_checks()
