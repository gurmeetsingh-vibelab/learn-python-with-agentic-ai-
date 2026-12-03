# Module 08: Enterprise Agentic Systems — Multi-Agent Ops, Guardrails, Observability & Evals

**Level:** Enterprise Capstone  
**Prerequisites:** Modules 01–07  
**Zero external packages required** (pure Python reference architecture matching production LangGraph / MCP / OpenTelemetry / DeepEval patterns)

## What You Will Learn

Building an agent that works once on your laptop is easy; shipping an enterprise agent that handles adversarial inputs, multi-domain tasks, cost caps, and automated CI regression checks requires three senior disciplines:

1. **Multi-Agent Orchestration & Handoffs** ([Lesson 22](lessons/lesson_22_multi_agent_orchestration_and_handoffs/notes_22.md))
   - Designing Supervisor + Specialist Workers (`DiagnosticsAgent`, `PolicyAgent`, `ExecutorAgent`, `VerifierAgent`) with bounded contexts and handoff loop guards.
2. **Enterprise Security & Reliability Guardrails** ([Lesson 23](lessons/lesson_23_enterprise_guardrails_rbac_pii_and_budgets/notes_23.md))
   - Defending against prompt injection, redacting PII/secrets, enforcing deterministic RBAC + financial thresholds, and tripping cost/token circuit breakers.
3. **Observability & Automated Agent Evals** ([Lesson 24](lessons/lesson_24_observability_traces_and_agent_evals/notes_24.md))
   - Capturing OpenTelemetry-style trace spans (`latency_ms`, `tokens`, `cost_usd`) and running automated **Trajectory + Groundedness CI Evals**.

## Flagship Capstone Project

- **[Enterprise Incident & FinOps Multi-Agent Platform](project_enterprise_incident_finops_platform/README.md)**
  - Unifies the full 8-module curriculum: Multi-Agent Supervisor, decoupled MCP Tool Server, Guardrails (Injection + PII + RBAC + \$100 deterministic refund policy), SQLite HITL Pause/Resume, Trace Collector, and an automated Golden + Adversarial Eval Suite.
