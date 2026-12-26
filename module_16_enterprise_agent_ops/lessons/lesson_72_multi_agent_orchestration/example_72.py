"""Lesson 72 Example: Multi-Agent Orchestration.

Demonstrates the Supervisor pattern coordinating narrow, least-privilege
specialists (DiagnosticsAgent, FinOpsAgent, VerifierAgent) using typed
HandoffPacket dataclasses, a SpecialistAgent Protocol, a pre-check
max_handoffs guard against A -> B -> A ping-pong loops, and an independent
Verifier that rejects empty or ungrounded evidence.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal, Protocol, runtime_checkable

AgentStatus = Literal["ok", "handoff", "rejected", "error"]


@dataclass
class HandoffPacket:
    """Structured contract passed between Supervisor and specialists."""

    task_id: str
    goal: str
    from_agent: str
    to_agent: str
    allowed_tools: tuple[str, ...]
    context: dict[str, object] = field(default_factory=dict)
    evidence: list[str] = field(default_factory=list)
    hop_count: int = 0


@dataclass
class AgentResult:
    """Outcome returned by a specialist agent."""

    agent_name: str
    status: AgentStatus
    summary: str
    evidence: list[str] = field(default_factory=list)
    next_agent: str | None = None
    tools_used: list[str] = field(default_factory=list)


@runtime_checkable
class SpecialistAgent(Protocol):
    """Structural interface satisfied by every specialist agent."""

    name: str
    permitted_tools: tuple[str, ...]

    def run(self, packet: HandoffPacket) -> AgentResult: ...


class DiagnosticsAgent:
    """Reads incident logs and metrics only (no billing or write tools)."""

    name = "diagnostics"
    permitted_tools = ("fetch_error_logs", "query_latency_metrics")

    def run(self, packet: HandoffPacket) -> AgentResult:
        service = str(packet.context.get("service", "checkout-api"))
        if packet.context.get("simulate_pingpong"):
            return AgentResult(
                agent_name=self.name,
                status="handoff",
                summary=f"Need FinOps check before finishing {service}.",
                evidence=[f"logs:{service}:503_spike=14%"],
                next_agent="finops",
                tools_used=["fetch_error_logs"],
            )
        if packet.context.get("simulate_empty_evidence"):
            return AgentResult(
                agent_name=self.name,
                status="ok",
                summary=f"Everything looks fine on {service}.",
                evidence=[],
                tools_used=[],
            )
        evidence = [
            f"logs:{service}:503_spike=14%",
            f"metrics:{service}:p99_ms=1840",
        ]
        return AgentResult(
            agent_name=self.name,
            status="ok",
            summary=f"Isolated elevated 503s and p99 latency on {service}.",
            evidence=evidence,
            tools_used=["fetch_error_logs", "query_latency_metrics"],
        )


class FinOpsAgent:
    """Reads cloud spend and right-sizing recommendations only."""

    name = "finops"
    permitted_tools = ("query_cost_report", "list_idle_nodes")

    def run(self, packet: HandoffPacket) -> AgentResult:
        service = str(packet.context.get("service", "checkout-api"))
        if packet.context.get("simulate_pingpong"):
            return AgentResult(
                agent_name=self.name,
                status="handoff",
                summary=f"Sending {service} back to diagnostics for confirmation.",
                evidence=[f"cost:{service}:daily_usd=420"],
                next_agent="diagnostics",
                tools_used=["query_cost_report"],
            )
        evidence = [
            f"cost:{service}:daily_usd=420",
            f"cost:{service}:idle_gpu_nodes=2",
        ]
        return AgentResult(
            agent_name=self.name,
            status="ok",
            summary=f"{service} spends $420/day with 2 idle GPU nodes.",
            evidence=evidence,
            tools_used=["query_cost_report", "list_idle_nodes"],
        )


class VerifierAgent:
    """Independent auditor: rejects empty or unverified claims."""

    name = "verifier"
    permitted_tools = ("verify_evidence_refs",)

    def run(self, packet: HandoffPacket) -> AgentResult:
        if not packet.evidence:
            return AgentResult(
                agent_name=self.name,
                status="rejected",
                summary="Rejected: no supporting evidence attached.",
                evidence=[],
                tools_used=["verify_evidence_refs"],
            )
        valid = [item for item in packet.evidence if ":" in item]
        if len(valid) != len(packet.evidence):
            return AgentResult(
                agent_name=self.name,
                status="rejected",
                summary="Rejected: malformed evidence entries detected.",
                evidence=valid,
                tools_used=["verify_evidence_refs"],
            )
        return AgentResult(
            agent_name=self.name,
            status="ok",
            summary=f"Verified {len(valid)} evidence items.",
            evidence=valid,
            tools_used=["verify_evidence_refs"],
        )


class SupervisorOrchestrator:
    """Routes work to specialists, enforces max_handoffs, and requires verification."""

    def __init__(
        self,
        specialists: dict[str, SpecialistAgent],
        verifier: SpecialistAgent,
        max_handoffs: int = 4,
    ) -> None:
        self.specialists = specialists
        self.verifier = verifier
        self.max_handoffs = max_handoffs

    def _plan_initial_route(self, goal: str) -> str:
        lowered = goal.lower()
        if "cost" in lowered or "spend" in lowered or "finops" in lowered:
            return "finops"
        return "diagnostics"

    def run(
        self,
        task_id: str,
        goal: str,
        context: dict[str, object] | None = None,
    ) -> dict[str, object]:
        ctx = dict(context or {})
        current = self._plan_initial_route(goal)
        evidence: list[str] = []
        history: list[str] = []
        handoffs = 0

        while True:
            # Pre-check BEFORE executing the specialist to stop A -> B -> A loops.
            if handoffs >= self.max_handoffs:
                return {
                    "task_id": task_id,
                    "status": "halted_max_handoffs",
                    "handoffs": handoffs,
                    "route": history,
                    "summary": f"Stopped after {handoffs} handoffs (limit={self.max_handoffs}).",
                    "evidence": evidence,
                }

            agent = self.specialists.get(current)
            if agent is None:
                return {
                    "task_id": task_id,
                    "status": "error",
                    "handoffs": handoffs,
                    "route": history,
                    "summary": f"Unknown specialist: {current!r}",
                    "evidence": evidence,
                }

            packet = HandoffPacket(
                task_id=task_id,
                goal=goal,
                from_agent=history[-1] if history else "supervisor",
                to_agent=current,
                allowed_tools=agent.permitted_tools,
                context=ctx,
                evidence=list(evidence),
                hop_count=handoffs,
            )
            result = agent.run(packet)
            history.append(current)
            handoffs += 1
            for item in result.evidence:
                if item not in evidence:
                    evidence.append(item)

            if result.status == "handoff" and result.next_agent:
                current = result.next_agent
                continue

            # Independent Verifier always checks final evidence before returning.
            verify_packet = HandoffPacket(
                task_id=task_id,
                goal=goal,
                from_agent=current,
                to_agent=self.verifier.name,
                allowed_tools=self.verifier.permitted_tools,
                context=ctx,
                evidence=list(evidence),
                hop_count=handoffs,
            )
            verdict = self.verifier.run(verify_packet)
            history.append(self.verifier.name)
            return {
                "task_id": task_id,
                "status": "verified" if verdict.status == "ok" else "rejected",
                "handoffs": handoffs,
                "route": history,
                "summary": f"{result.summary} | Verifier: {verdict.summary}",
                "evidence": verdict.evidence,
            }


def main() -> None:
    specialists: dict[str, SpecialistAgent] = {
        "diagnostics": DiagnosticsAgent(),
        "finops": FinOpsAgent(),
    }
    verifier = VerifierAgent()
    orchestrator = SupervisorOrchestrator(specialists, verifier, max_handoffs=3)

    print("Protocol check:", isinstance(specialists["diagnostics"], SpecialistAgent))

    scenarios = [
        ("INC-101", "Investigate 503 latency spike", {"service": "checkout-api"}),
        ("FIN-202", "Audit daily cloud cost spike", {"service": "ml-ranker"}),
        (
            "INC-303",
            "Investigate latency loop",
            {"service": "search-api", "simulate_pingpong": True},
        ),
        (
            "INC-404",
            "Check empty evidence claim",
            {"service": "billing-api", "simulate_empty_evidence": True},
        ),
    ]

    for task_id, goal, ctx in scenarios:
        outcome = orchestrator.run(task_id, goal, ctx)
        print(
            f"[{outcome['task_id']}] status={outcome['status']} "
            f"handoffs={outcome['handoffs']} route={' -> '.join(outcome['route'])}"
        )
        print(f"  summary: {outcome['summary']}")


if __name__ == "__main__":
    main()
