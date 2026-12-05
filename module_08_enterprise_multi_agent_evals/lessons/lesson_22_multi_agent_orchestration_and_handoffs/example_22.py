"""Lesson 22 Example: Composition & Handoffs -> Supervisor Multi-Agent Orchestration.

WHAT WE ARE BUILDING
--------------------
A bounded multi-agent supervisor (`SupervisorOrchestrator`) that routes incoming requests
to narrow specialist agents (`DiagnosticsAgent`, `FinOpsAgent`), collects structured
`HandoffPacket` evidence, gates completion through an independent `VerifierAgent`, and
stops runaway handoff cycles with a strict `max_handoffs` ceiling.

WHY IT MATTERS
--------------
Single-agent prompts with dozens of mixed SRE and billing tools suffer from tool
confusion, instruction dilution, and self-grading bias. Splitting responsibilities
across specialists with a typed `HandoffPacket` contract keeps each agent focused while
preventing infinite `A -> B -> A` loops.

HOW IT WORKS
------------
1. `HandoffPacket` defines the structured payload passed between agents (`worker`,
   `summary`, `evidence`, `next_worker`).
2. `SpecialistAgent(Protocol)` defines a structural typing contract (`name` + `handle`)
   so any matching class plugs in without inheritance.
3. `SupervisorOrchestrator` indexes specialists in `self._workers` via a dict
   comprehension, picks the starting worker, and loops `while current is not None:`
   while checking `handoffs >= max_handoffs` *before* each step.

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
    # `field(default_factory=list)` calls `list()` fresh for EACH new packet instance.
    # Writing `evidence: list[str] = []` is forbidden in dataclasses because every
    # instance would share the exact same mutable list object.
    evidence: list[str] = field(default_factory=list)
    # Union type `str | None`: either a target worker name (e.g. "verifier") or `None` to stop.
    next_worker: str | None = None


class SpecialistAgent(Protocol):
    """Structural interface (duck-typing contract) every specialist must satisfy.

    Any class defining `name: str` and a matching `handle(...)` method automatically
    satisfies `SpecialistAgent`—no explicit base-class inheritance is required.
    The `...` (`Ellipsis`) body marks this as a type-only interface signature.
    """

    name: str

    def handle(self, goal: str, shared_evidence: list[str]) -> HandoffPacket: ...


class DiagnosticsAgent:
    """Specialist responsible for inspecting service outages and error spikes."""

    # Class attribute read by SupervisorOrchestrator's dict comprehension (`s.name`).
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
        # Empty list `[]` is falsy in Python, so `if not shared_evidence:` catches zero evidence.
        if not shared_evidence:
            return HandoffPacket(
                worker=self.name,
                summary="REJECTED: No evidence gathered.",
                next_worker=None,
            )
        return HandoffPacket(
            worker=self.name,
            summary=f"VERIFIED {len(shared_evidence)} evidence item(s) for final report.",
            next_worker=None,  # `None` tells the supervisor's `while current is not None:` loop to stop
        )


class SupervisorOrchestrator:
    """Routes incoming tasks to specialist agents and enforces a handoff budget."""

    def __init__(self, specialists: list[SpecialistAgent]) -> None:
        # Dict comprehension indexes specialists by `.name` for O(1) lookup during handoffs.
        # Leading underscore `_workers` signals internal state not meant for external mutation.
        self._workers = {s.name: s for s in specialists}

    def pick_initial_worker(self, goal: str) -> str:
        """Select the narrowest starting specialist based on intent keywords."""
        low = goal.lower()  # Normalize case so "INVOICE" or "Invoice" matches reliably
        if "invoice" in low or "refund" in low or "charge" in low:
            return "finops"
        return "diagnostics"

    def run(self, goal: str, max_handoffs: int = 4) -> dict[str, object]:
        """Execute bounded specialist handoffs until `next_worker` is None or budget runs out."""
        current: str | None = self.pick_initial_worker(goal)
        evidence: list[str] = []
        trace: list[str] = []
        handoffs = 0

        # Always compare against `None` with `is not None` (identity check), never `while current:`.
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
    # Store small single-purpose `lambda` callables in a dict and compose `exclaim(upper(text))`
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
