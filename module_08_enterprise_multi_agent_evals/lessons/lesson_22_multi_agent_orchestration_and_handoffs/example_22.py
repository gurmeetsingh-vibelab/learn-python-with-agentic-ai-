"""Lesson 22 Example: Composition & Handoffs -> Supervisor Multi-Agent Orchestration.

What this script demonstrates:
- Part A: Composing small single-purpose worker functions stored in a dictionary.
- Part B: Routing tasks across specialist classes (`DiagnosticsAgent`, `FinOpsAgent`)
          that implement a shared `SpecialistAgent` `Protocol`, handing off via structured
          `HandoffPacket` dataclasses, verifying evidence with `VerifierAgent`, and
          preventing infinite handoff loops with `max_handoffs`.

Run this file:
    python module_08_enterprise_multi_agent_evals/lessons/lesson_22_multi_agent_orchestration_and_handoffs/example_22.py
"""

from dataclasses import dataclass, field
from typing import Protocol


@dataclass
class HandoffPacket:
    """Structured contract passed from a specialist worker back to the supervisor."""

    worker: str
    summary: str
    # `field(default_factory=list)` creates a brand-new empty list for EACH instance.
    # (Writing `evidence: list[str] = []` is forbidden in dataclasses because every
    # packet would accidentally share the exact same list object!)
    evidence: list[str] = field(default_factory=list)
    # `str | None` means either a worker name string (e.g. "verifier") or `None` to stop.
    next_worker: str | None = None


class SpecialistAgent(Protocol):
    """Structural interface (duck-typing contract) every specialist must satisfy.

    Any class that has a `name: str` attribute and a matching `handle(...)` method
    automatically satisfies `SpecialistAgent`—no explicit inheritance required.
    """

    name: str

    def handle(self, goal: str, shared_evidence: list[str]) -> HandoffPacket: ...


class DiagnosticsAgent:
    """Specialist responsible for inspecting service outages and error spikes."""

    name = "diagnostics"

    def handle(self, goal: str, shared_evidence: list[str]) -> HandoffPacket:
        finding = "checkout-api: 503 error rate 14% after v3.2 deploy"
        return HandoffPacket(
            worker=self.name,
            summary="Identified post-deploy 503 spike.",
            evidence=[finding],
            next_worker="verifier",  # Hand off to independent verifier next
        )


class FinOpsAgent:
    """Specialist responsible for billing discrepancies, invoices, and refunds."""

    name = "finops"

    def handle(self, goal: str, shared_evidence: list[str]) -> HandoffPacket:
        finding = "Invoice #INV-9921: duplicate $49.00 charge confirmed"
        return HandoffPacket(
            worker=self.name,
            summary="Confirmed duplicate billing charge.",
            evidence=[finding],
            next_worker="verifier",  # Hand off to independent verifier next
        )


class VerifierAgent:
    """Independent quality gate checking that evidence is non-empty before completion."""

    name = "verifier"

    def handle(self, goal: str, shared_evidence: list[str]) -> HandoffPacket:
        # Empty list `[]` is falsy in Python, so `if not shared_evidence:` catches missing evidence.
        if not shared_evidence:
            return HandoffPacket(
                worker=self.name,
                summary="REJECTED: No evidence gathered.",
                next_worker=None,
            )
        return HandoffPacket(
            worker=self.name,
            summary=f"VERIFIED {len(shared_evidence)} evidence item(s) for final report.",
            next_worker=None,  # `None` tells the supervisor loop to terminate cleanly
        )


class SupervisorOrchestrator:
    """Routes incoming tasks to specialist agents and enforces a handoff budget."""

    def __init__(self, specialists: list[SpecialistAgent]) -> None:
        # Dict comprehension indexes specialists by `.name` for O(1) lookup during handoffs.
        # Leading underscore `_workers` signals internal state not meant for external mutation.
        self._workers = {s.name: s for s in specialists}

    def pick_initial_worker(self, goal: str) -> str:
        """Select the narrowest starting specialist based on intent keywords."""
        low = goal.lower()
        if "invoice" in low or "refund" in low or "charge" in low:
            return "finops"
        return "diagnostics"

    def run(self, goal: str, max_handoffs: int = 4) -> dict[str, object]:
        """Execute bounded specialist handoffs until `next_worker` is None or budget runs out."""
        current: str | None = self.pick_initial_worker(goal)
        evidence: list[str] = []
        trace: list[str] = []
        handoffs = 0

        # Always compare against `None` with `is not None` (identity check).
        while current is not None:
            # Check budget BEFORE running the next worker so `max_handoffs` is a strict ceiling.
            if handoffs >= max_handoffs:
                return {"completed": False, "reason": "max_handoffs_exceeded", "trace": trace}
            handoffs += 1
            worker = self._workers[current]
            packet = worker.handle(goal, evidence)
            trace.append(f"{packet.worker}: {packet.summary}")
            # `.extend(...)` unpacks items from `packet.evidence` into `evidence` (unlike `.append`, which nests a list).
            evidence.extend(packet.evidence)
            current = packet.next_worker

        return {"completed": True, "trace": trace, "evidence": evidence}


def main() -> None:
    # ------------------------------------------------------------------
    # PART A: Simple Object Composition Basics
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE WORKER COMPOSITION BASICS ===")
    # Store small single-purpose callables in a dict and compose `exclaim(upper(text))`
    sample_workers = {"upper": lambda s: s.upper(), "exclaim": lambda s: s + "!"}
    val = sample_workers["exclaim"](sample_workers["upper"]("multi agent"))
    print("Composed worker output:", val, "\n")

    # ------------------------------------------------------------------
    # PART B: Supervisor Coordinating Specialists + Verifier
    # ------------------------------------------------------------------
    print("=== PART B: SUPERVISOR MULTI-AGENT ORCHESTRATION ===")
    # Composition in action: SupervisorOrchestrator owns specialist objects rather than inheriting from them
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
