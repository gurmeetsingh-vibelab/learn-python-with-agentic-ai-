# Flagship Capstone: Enterprise Incident & FinOps Multi-Agent Platform

The capstone project for **Learn Python with Agentic AI** combines **Modules 13–16** into a single, clean, zero-dependency Python standard library platform.

---

## Architecture Overview

```mermaid
flowchart TD
    U["User Request"] --> G["Guardrails (Injection Check + PII Redaction + Fencing)"]
    G -->|Blocked| B["Return blocked_injection + SEC-09"]
    G -->|Safe| R["Hybrid RAG (BM25-style + Cosine RRF)"]
    R --> S["SupervisorOrchestrator (pre-check max_handoffs)"]
    S --> D["DiagnosticsAgent"]
    S --> F["FinOpsAgent"]
    D --> GW["PlatformToolGateway (RBAC + PII Redact + Cost Breaker + Span)"]
    F --> GW
    GW --> M["MCPToolServer (JSON-RPC 2.0 tools/list & tools/call)"]
    D --> V["Independent VerifierAgent (evidence + citation guard)"]
    F --> V
    V -->|High-risk action| H["HITL Pending Approval (SQLite Checkpoint)"]
    H -->|Approved| REM["Remediation via MCPToolServer"]
    V -->|Verified| OUT["Traced Response + SQLite Checkpoint"]
```

---

## Subsystems Integrated

| Module | Subsystem in `platform_app.py` | Key Classes / Functions |
| :---: | :--- | :--- |
| **13** | Durable SQLite Checkpointing | `SQLiteCheckpointStore` (parameterized `?` queries, `:memory:` default) |
| **14** | Hybrid RAG & Citation Guard | `HybridKnowledgeBase`, `KnowledgeDoc`, `_embed_text`, `verify_citations` |
| **15** | MCP Decoupling & HITL Pause/Resume | `MCPToolServer`, `MCPToolClient`, `resume_approval` |
| **16.72** | Multi-Agent Orchestration | `SupervisorOrchestrator` (`EnterprisePlatform`), `HandoffPacket`, `SpecialistAgent`, `DiagnosticsAgent`, `FinOpsAgent`, `VerifierAgent` |
| **16.73** | Guardrails, RBAC & PII | `detect_prompt_injection`, `fence_untrusted_data`, `redact_pii`, `RBACPolicyEngine`, `CostCircuitBreaker` |
| **16.74** | Observability & Trace Spans | `AgentTracer`, `SpanRecord`, `build_tree()`, `summary()` |
| **16.75** | Automated Evals & CI Gate | `eval_suite.py` (`EvalCase`, golden + red-team cases, judge rubric, exit-code gate) |

---

## Files

- `platform_app.py` — Complete platform implementation + runnable CLI demo
- `eval_suite.py` — Golden & adversarial red-team eval harness with CI pass/fail gating
- `test_platform.py` — 10-test `unittest` suite covering every subsystem

---

## Run Commands

Run from the repository root (`learn-python-with-agentic-ai-`):

```bash
python3 module_16_enterprise_agent_ops/project_enterprise_incident_finops_platform/platform_app.py
python3 module_16_enterprise_agent_ops/project_enterprise_incident_finops_platform/eval_suite.py
python3 -m unittest discover -s module_16_enterprise_agent_ops/project_enterprise_incident_finops_platform -p "test_*.py" -v
```
