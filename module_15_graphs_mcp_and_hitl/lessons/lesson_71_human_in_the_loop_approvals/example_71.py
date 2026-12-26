# Lesson 71 Example: Human-in-the-Loop (HITL) Approvals
# Demonstrates risk classification, InterruptRequest snapshots, pending queues,
# unique resume tokens, audit logging, and double-resume prevention.

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Literal
import uuid

RiskLevel = Literal["read_only", "write", "destructive"]
DecisionStatus = Literal["pending", "approved", "rejected"]

RISK_POLICY: dict[str, RiskLevel] = {
    "get_order": "read_only",
    "check_service": "read_only",
    "issue_refund": "write",
    "update_sql_row": "write",
    "delete_account": "destructive",
    "deploy_prod": "destructive",
}


class ApprovalError(RuntimeError):
    """Base error for HITL approval workflow violations."""


class UnknownResumeTokenError(ApprovalError):
    """Raised when a resume token does not exist in the queue."""


class DoubleResumeError(ApprovalError):
    """Raised when attempting to resolve an already-resolved interrupt."""


@dataclass(frozen=True)
class InterruptRequest:
    """Immutable snapshot emitted when an agent pauses for human sign-off."""

    resume_token: str
    session_id: str
    tool_name: str
    arguments: dict[str, Any]
    risk_level: RiskLevel
    reason: str
    created_at: str


@dataclass(frozen=True)
class AuditRecord:
    """Immutable record capturing who approved/rejected an action and why."""

    resume_token: str
    session_id: str
    tool_name: str
    risk_level: RiskLevel
    status: DecisionStatus
    reviewer: str
    note: str
    resolved_at: str


def classify_risk(tool_name: str) -> RiskLevel:
    """Fail-safe risk classifier: unknown tools default to 'destructive'."""
    return RISK_POLICY.get(tool_name, "destructive")


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@dataclass
class ApprovalGate:
    """Manages pending interrupts, resume tokens, and an append-only audit log."""

    pending: dict[str, InterruptRequest] = field(default_factory=dict)
    resolved: dict[str, AuditRecord] = field(default_factory=dict)
    audit_log: list[AuditRecord] = field(default_factory=list)

    def requires_approval(self, tool_name: str) -> bool:
        return classify_risk(tool_name) != "read_only"

    def request_interrupt(
        self,
        session_id: str,
        tool_name: str,
        arguments: dict[str, Any],
        reason: str,
    ) -> InterruptRequest:
        token = f"tok_{uuid.uuid4().hex[:12]}"
        req = InterruptRequest(
            resume_token=token,
            session_id=session_id,
            tool_name=tool_name,
            arguments=dict(arguments),
            risk_level=classify_risk(tool_name),
            reason=reason,
            created_at=_utc_now(),
        )
        self.pending[token] = req
        return req

    def resolve(
        self,
        resume_token: str,
        approved: bool,
        reviewer: str,
        note: str = "",
    ) -> AuditRecord:
        if resume_token in self.resolved:
            raise DoubleResumeError(
                f"Resume token {resume_token!r} was already resolved as "
                f"{self.resolved[resume_token].status!r}"
            )
        req = self.pending.pop(resume_token, None)
        if req is None:
            raise UnknownResumeTokenError(f"Unknown resume token: {resume_token!r}")

        status: DecisionStatus = "approved" if approved else "rejected"
        record = AuditRecord(
            resume_token=resume_token,
            session_id=req.session_id,
            tool_name=req.tool_name,
            risk_level=req.risk_level,
            status=status,
            reviewer=reviewer,
            note=note,
            resolved_at=_utc_now(),
        )
        self.resolved[resume_token] = record
        self.audit_log.append(record)
        return record


def main() -> None:
    gate = ApprovalGate()

    for tool in ("get_order", "issue_refund", "deploy_prod", "mystery_script"):
        print(f"Risk [{tool}]: {classify_risk(tool)} | needs_approval={gate.requires_approval(tool)}")

    print("\n=== Queueing Two High-Risk Actions ===")
    refund_req = gate.request_interrupt(
        session_id="sess-101",
        tool_name="issue_refund",
        arguments={"order_id": "ORD-42", "amount_usd": 250.0},
        reason="Refund exceeds auto-approval threshold",
    )
    deploy_req = gate.request_interrupt(
        session_id="sess-102",
        tool_name="deploy_prod",
        arguments={"service": "payments", "version": "2.4.1"},
        reason="Production deploy requires on-call sign-off",
    )
    print(f"Pending queue size: {len(gate.pending)}")

    rec1 = gate.resolve(refund_req.resume_token, approved=True, reviewer="alice", note="Verified receipt")
    rec2 = gate.resolve(deploy_req.resume_token, approved=False, reviewer="bob", note="Freeze window active")
    print("Resolved 1:", rec1.tool_name, "->", rec1.status, f"by {rec1.reviewer}")
    print("Resolved 2:", rec2.tool_name, "->", rec2.status, f"by {rec2.reviewer}")
    print(f"Pending queue size after resolve: {len(gate.pending)}")

    print("\n=== Double-Resume Protection Demo ===")
    try:
        gate.resolve(refund_req.resume_token, approved=True, reviewer="alice", note="Replay")
    except DoubleResumeError as exc:
        print("Blocked replay:", exc)


if __name__ == "__main__":
    main()
