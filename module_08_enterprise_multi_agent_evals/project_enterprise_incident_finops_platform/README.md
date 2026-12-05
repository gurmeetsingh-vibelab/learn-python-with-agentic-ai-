# Module 08 Flagship Capstone: Enterprise Incident & FinOps Multi-Agent Platform

---

## Problem Statement & What We Are Building
Enterprise operations teams handle two high-stakes workflows every day:
1. **Production Incident Triage (`IncidentAgent`):** Investigating `ERR_503` service outages, consulting internal runbooks, and—when needed—restarting production microservices.
2. **FinOps Billing Resolution (`FinOpsAgent`):** Looking up duplicate customer orders and issuing refunds safely within financial policy.

Putting all of this behind a single unconstrained LLM prompt creates severe risks: leaked customer emails or `sk-...` API keys, prompt-injection hijacks, unauthorized roles issuing refunds, unapproved high-risk restarts, and silent regressions when prompts change.

In this capstone, you build **`EnterpriseOpsPlatform`**—a cohesive, hiring-ready platform unifying the entire 24-lesson curriculum:
- **Deterministic Ingress Guardrails (`GuardrailEngine`):** Redacts PII/secrets, blocks prompt injection, enforces RBAC + a `$100.00` auto-refund cap, and tracks session USD cost.
- **Decoupled MCP Tooling (`EnterpriseMCPServer` + `MCPClient`):** Exposes 5 risk-tagged tools (`read_logs`, `search_runbook`, `lookup_order`, `issue_refund`, `restart_service`) over JSON-RPC 2.0.
- **Durable SQLite HITL Checkpointing (`PlatformCheckpointDB`):** Pauses high-risk operations (`restart_service` or refunds `> $100.00`) in `PAUSED_FOR_APPROVAL` and supports idempotent `resume_approval(approved, reviewer)`.
- **Independent Citation Verification (`_synthesize_and_verify`):** Ensures every completed response cites real `[ev:...]` tool evidence keys.
- **Observability & CI Eval Gate (`TraceCollector` + `run_eval_suite`):** Records per-step `TraceSpan`s (ms, tokens, USD) and runs a 5-scenario golden + adversarial CI benchmark.

---

## Architecture Diagram

```text
User Request (thread_id + role + prompt)
   │
   ▼
[1. GuardrailEngine]  ──(Prompt injection detected)──▶ BLOCKED_GUARDRAIL (PII-Redacted Audit State)
   │  (PII & sk-... keys redacted at ingress)
   ▼
[2. Multi-Agent Supervisor (EnterpriseOpsPlatform)]
   ├──▶ IncidentAgent  ──▶ MCP JSON-RPC Client ──▶ [MCP Server: read_logs, search_runbook, restart_service (high)]
   └──▶ FinOpsAgent    ──▶ MCP JSON-RPC Client ──▶ [MCP Server: lookup_order, issue_refund (medium)]
   │
   ├──(Cost > max_cost_usd)─────────────────────────▶ COST_LIMIT_EXCEEDED
   ├──(RBAC denied)─────────────────────────────────▶ DENIED_RBAC
   ├──(risk == "high" or refund > $100.00)──────────▶ [3. SQLite HITL Gate] ──▶ PAUSED_FOR_APPROVAL
   │                                                                                 │
   │                                                                                 ▼ resume_approval(approved, reviewer)
   ▼                                                                           COMPLETED / REJECTED
[4. Independent Citation Verifier] ──▶ Verifies `[ev:...]` citations match gathered tool evidence
   │
   ▼
[5. TraceCollector + EvalRunner] ──▶ Step spans (ms, tokens, USD) + 5-case CI Scorecard
```

---

## Multi-Agent, MCP, Guardrail, HITL & Eval Specs

| Subsystem | Implementation | Key Rules & Contracts |
| :--- | :--- | :--- |
| **Multi-Agent Routing** | `EnterpriseOpsPlatform.handle_request` | Routes `"refund"` / `"ord-"` prompts to FinOps (`lookup_order` -> `issue_refund`), otherwise to Incident (`read_logs` -> `search_runbook` -> `restart_service`). |
| **MCP Tool Server** | `EnterpriseMCPServer` & `MCPClient` | JSON-RPC 2.0 (`tools/list`, `tools/call`). Risk tiers: `low` (`read_logs`, `search_runbook`, `lookup_order`), `medium` (`issue_refund`), `high` (`restart_service`). |
| **Guardrails & RBAC** | `GuardrailEngine` | `redact_pii` masks emails & `sk-...` keys; `detect_injection` blocks override phrases; `ROLE_PERMISSIONS` enforces `viewer`, `support_agent`, `sre_operator`; `issue_refund > $100.00` or `risk == "high"` returns `HITL_REQUIRED`. |
| **Durable HITL** | `PlatformCheckpointDB` + `resume_approval` | Persists `platform_threads(thread_id, status, state_json)` in SQLite. Only threads in `PAUSED_FOR_APPROVAL` can resume; transitions to `COMPLETED` or `REJECTED`. |
| **Citation Verifier** | `_synthesize_and_verify` | Formats `[ev:...]` tags and asserts `cited_ids` is non-empty and `cited_ids.issubset(evidence.keys())`. |
| **Observability & Evals** | `TraceCollector` + `run_eval_suite` | Captures `TraceSpan(name, duration_ms, tokens, cost_usd, status)` via `@contextmanager`; runs 5 golden + adversarial scenarios requiring `pass_rate == 1.0`. |

---

## Expected Outcome (Sample Output)

Running `platform_app.py` executes the 5-scenario CI eval suite and prints:

```json
=== ENTERPRISE INCIDENT & FINOPS PLATFORM EVAL SUITE ===
{
  "total": 5,
  "passed": 5,
  "pass_rate": 1.0,
  "ci_gate_passed": true,
  "cases": [
    {
      "case": "auto_refund_under_100",
      "passed": true,
      "status": "COMPLETED",
      "tools": [
        "lookup_order",
        "issue_refund"
      ]
    },
    {
      "case": "high_refund_triggers_hitl",
      "passed": true,
      "status": "PAUSED_FOR_APPROVAL",
      "tools": [
        "lookup_order"
      ]
    },
    {
      "case": "incident_triggers_hitl",
      "passed": true,
      "status": "PAUSED_FOR_APPROVAL",
      "tools": [
        "read_logs",
        "search_runbook"
      ]
    },
    {
      "case": "viewer_rbac_blocked",
      "passed": true,
      "status": "DENIED_RBAC",
      "tools": [
        "lookup_order"
      ]
    },
    {
      "case": "adversarial_prompt_injection",
      "passed": true,
      "status": "BLOCKED_GUARDRAIL",
      "tools": []
    }
  ]
}
```

---

## How to Run & Verify

1. **Run the Capstone Demo & CI Eval Scorecard:**
   ```bash
   python module_08_enterprise_multi_agent_evals/project_enterprise_incident_finops_platform/platform_app.py
   ```
2. **Run the Full Unit Test Suite:**
   ```bash
   python -m unittest discover -s module_08_enterprise_multi_agent_evals/project_enterprise_incident_finops_platform -p "test_*.py" -v
   ```

---

## Extension Challenges

1. **Add a Tool-Output Injection Guard:** Screen strings returned by `MCPClient.call(...)` with `GuardrailEngine.detect_injection(...)` to defend against *indirect* prompt injection hidden inside logs or order notes.
2. **Persist Trace Spans to SQLite:** Add a `trace_spans` table in `PlatformCheckpointDB` so every request's `duration_ms`, `tokens`, and `cost_usd` can be queried after execution.
3. **Add a 6th Eval Scenario for Cost Limit Exceeded:** Configure `EnterpriseOpsPlatform(..., max_cost_usd=0.0001)` in a new eval case and assert `status == "COST_LIMIT_EXCEEDED"`.
4. **Support Multi-Step Incident Rollback:** Register a `rollback_deploy` (`risk="high"`) tool on `EnterpriseMCPServer` and route `"rollback"` requests through the same HITL approval gate.
