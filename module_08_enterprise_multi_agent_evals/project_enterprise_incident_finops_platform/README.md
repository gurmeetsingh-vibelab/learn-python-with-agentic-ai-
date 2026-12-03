# Module 08 Flagship Capstone: Enterprise Incident & FinOps Multi-Agent Platform

## Architecture Overview
This capstone unifies the entire **24-lesson Python-to-Enterprise-Agentic-AI curriculum** into one cohesive, hiring-ready system:

```text
User Request (with role + thread_id)
   │
   ▼
[1. GuardrailEngine]  ──(Injection detected)──▶ BLOCKED_GUARDRAIL (Redacted Audit Log)
   │ (PII redacted, cost budget active)
   ▼
[2. Multi-Agent Supervisor]
   ├──▶ IncidentAgent  ──▶ MCP JSON-RPC Client ──▶ [MCP Tool Server: read_logs, search_runbook, restart_service]
   └──▶ FinOpsAgent    ──▶ MCP JSON-RPC Client ──▶ [MCP Tool Server: lookup_order, issue_refund]
   │
   ├──(High-risk / refund > $100)──▶ [3. SQLite HITL Gate] ──▶ PAUSED_FOR_APPROVAL ──▶ resume(approved, reviewer)
   │
   ▼
[4. CitationVerifierAgent] ──▶ Verifies answer cites valid retrieved/tool evidence
   │
   ▼
[5. TraceCollector + EvalRunner] ──▶ Step spans (ms, tokens, USD) + CI Scorecard
```

## Key Production Capabilities Demonstrated
- **Multi-Agent Orchestration:** Supervisor routes between `IncidentAgent`, `FinOpsAgent`, and `VerifierAgent`.
- **Decoupled Tooling (MCP):** Tools run behind a JSON-RPC 2.0 `EnterpriseMCPServer` (`tools/list`, `tools/call`).
- **Defense-in-Depth Guardrails:** Prompt-injection blocking, regex PII/secret redaction, RBAC tool permissions, deterministic `\$100` refund cap, and session cost circuit breakers.
- **Durable HITL Workflows:** SQLite checkpoints pause high-risk operations (`restart_service` or refunds `> \$100`) and enforce idempotent approve/reject resume.
- **Observability & Automated CI Evals:** Records span traces and executes a multi-scenario golden + adversarial benchmark suite.

## Run the Capstone Demo & Eval Scorecard
```bash
python module_08_enterprise_multi_agent_evals/project_enterprise_incident_finops_platform/platform_app.py
```

## Run the Test Suite
```bash
python -m unittest discover -s module_08_enterprise_multi_agent_evals/project_enterprise_incident_finops_platform -p "test_*.py" -v
```
