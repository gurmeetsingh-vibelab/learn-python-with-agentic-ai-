"""Lesson 22 Example: Composition & Handoffs -> Supervisor Multi-Agent Orchestration.

Run this file:
    python module_08_enterprise_multi_agent_evals/lessons/lesson_22_multi_agent_orchestration_and_handoffs/example_22.py
"""

from dataclasses import dataclass, field
from typing import Protocol


@dataclass
class HandoffPacket:
    worker: str
    summary: str
    evidence: list[str] = field(default_factory=list)
    next_worker: str | None = None


class SpecialistAgent(Protocol):
    name: str

    def handle(self, goal: str, shared_evidence: list[str]) -> HandoffPacket: ...


class DiagnosticsAgent:
    name = "diagnostics"

    def handle(self, goal: str, shared_evidence: list[str]) -> HandoffPacket:
        finding = "checkout-api: 503 error rate 14% after v3.2 deploy"
        return HandoffPacket(
            worker=self.name,
            summary="Identified post-deploy 503 spike.",
            evidence=[finding],
            next_worker="verifier",
        )


class FinOpsAgent:
    name = "finops"

    def handle(self, goal: str, shared_evidence: list[str]) -> HandoffPacket:
        finding = "Invoice #INV-9921: duplicate $49.00 charge confirmed"
        return HandoffPacket(
            worker=self.name,
            summary="Confirmed duplicate billing charge.",
            evidence=[finding],
            next_worker="verifier",
        )


class VerifierAgent:
    name = "verifier"

    def handle(self, goal: str, shared_evidence: list[str]) -> HandoffPacket:
        if not shared_evidence:
            return HandoffPacket(worker=self.name, summary="REJECTED: No evidence gathered.", next_worker=None)
        return HandoffPacket(
            worker=self.name,
            summary=f"VERIFIED {len(shared_evidence)} evidence item(s) for final report.",
            next_worker=None,
        )


class SupervisorOrchestrator:
    """Routes incoming tasks to specialist agents and enforces a handoff budget."""

    def __init__(self, specialists: list[SpecialistAgent]) -> None:
        self._workers = {s.name: s for s in specialists}

    def pick_initial_worker(self, goal: str) -> str:
        low = goal.lower()
        if "invoice" in low or "refund" in low or "charge" in low:
            return "finops"
        return "diagnostics"

    def run(self, goal: str, max_handoffs: int = 4) -> dict[str, object]:
        current: str | None = self.pick_initial_worker(goal)
        evidence: list[str] = []
        trace: list[str] = []
        handoffs = 0

        while current is not None:
            if handoffs >= max_handoffs:
                return {"completed": False, "reason": "max_handoffs_exceeded", "trace": trace}
            handoffs += 1
            worker = self._workers[current]
            packet = worker.handle(goal, evidence)
            trace.append(f"{packet.worker}: {packet.summary}")
            evidence.extend(packet.evidence)
            current = packet.next_worker

        return {"completed": True, "trace": trace, "evidence": evidence}


def main() -> None:
    # ------------------------------------------------------------------
    # PART A: Simple Object Composition Basics
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE WORKER COMPOSITION BASICS ===")
    sample_workers = {"upper": lambda s: s.upper(), "exclaim": lambda s: s + "!"}
    val = sample_workers["exclaim"](sample_workers["upper"]("multi agent"))
    print("Composed worker output:", val, "\n")

    # ------------------------------------------------------------------
    # PART B: Supervisor Coordinating Specialists + Verifier
    # ------------------------------------------------------------------
    print("=== PART B: SUPERVISOR MULTI-AGENT ORCHESTRATION ===")
    supervisor = SupervisorOrchestrator([DiagnosticsAgent(), FinOpsAgent(), VerifierAgent()])

    for request in [
        "Investigate checkout-api 503 outage",
        "Customer reports duplicate charge on invoice #INV-9921",
    ]:
        report = supervisor.run(request)
        print(f"Request: {request}")
        print(f"  Completed: {report['completed']} | Trace: {report['trace']}")


if __name__ == "__main__":
    main()
