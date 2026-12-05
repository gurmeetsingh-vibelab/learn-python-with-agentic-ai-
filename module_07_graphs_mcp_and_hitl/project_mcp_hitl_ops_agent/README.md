# Module 07 Project: Decoupled Ops Agent over MCP with State Graph & HITL Gate

## Problem Statement & What We Are Building
Production incident-response agents face three competing requirements at once:
1. **Tool Isolation:** Diagnostic and remediation tools (`read_logs`, `read_metrics`, `restart_service`) should live behind a clean protocol boundary rather than being hardcoded into the agent loop.
2. **Self-Correction:** Fixing an outage often takes more than one pass (e.g., restarting a worker first, verifying health, and then flushing a stale edge cache on pass 2).
3. **Human Safety:** Read-only diagnostics can run automatically, but high-risk mutations (`restart_service`) must **pause**, survive process restarts in SQLite, and wait for explicit human approval before executing.

In this capstone project, we combine **Lesson 19 (Cyclic State Graphs)**, **Lesson 20 (MCP JSON-RPC Tool Servers)**, and **Lesson 21 (Durable HITL Interrupts & Resume)** into a single cohesive Ops Agent (`ops_graph_agent.py`) verified by unit tests (`test_ops_graph_agent.py`).

---

## Architecture Diagram

```text
┌───────────────────────────┐   JSON-RPC 2.0 ("tools/list", "tools/call")   ┌───────────────────────────┐
│       OpsGraphAgent       │ ────────────────────────────────────────────▶ │       OpsMCPServer        │
│    + MCPClient ("Brain")  │ ◀──────────────────────────────────────────── │         ("Hands")         │
└─────────────┬─────────────┘                                               │ - read_logs (risk="low")  │
              │                                                             │ - read_metrics (low)      │
              ▼                                                             │ - restart_service (high)  │
┌─────────────────────────────────────────────────────────────────────────┐ └───────────────────────────┘
│                       State Graph & HITL Lifecycle                      │
│                                                                         │
│  [diagnose] ──▶ [propose_fix] ──▶ [HITL Gate: PAUSED_FOR_APPROVAL]      │
│                                           │                             │
│                    ┌──────────────────────┴──────────────────────┐      │
│                    ▼ (approved=False)                            ▼ (approved=True)
│               [REJECTED]                                 [execute_fix] ◀───────┐
│         (0 executions, END)                                    │               │
│                                                                ▼               │
│                                                            [verify] ──(ok=False)
│                                                                │
│                                                           (ok=True)
│                                                                ▼
│                                                           [COMPLETED]
└─────────────────────────────────────────────────────────────────────────┘
              ▲                                                  │
              └────────── OpsCheckpointDB (SQLite) ──────────────┘
```

---

## MCP, Graph & HITL Specifications

### 1. MCP Server & Client (`OpsMCPServer`, `MCPClient`)
- **Tool Registration (`@srv.tool(name, risk=...)`):** Captures `fn.__doc__` as description, `risk` tier (`"low"` or `"high"`), and the Python callable inside `MCPTool`.
- **JSON-RPC 2.0 Boundary:** `MCPClient` communicates strictly through `handle_json(raw_request)` using `json.dumps` / `json.loads`:
  - `tools/list` returns JSON-safe tool metadata (`name`, `description`, `risk`—never `fn`).
  - `tools/call` unpacks `arguments` via `spec.fn(**args)`, catching `TypeError` and returning `-32602` (`Invalid params`) or `-32601` (`Unknown method`).

### 2. Cyclic State Graph (`OpsGraphAgent`)
- **`start_remediation(thread_id, service)`:** Calls `read_logs` and `read_metrics` via MCP, initializes state (`attempts=0`, `verified_healthy=False`, `trace=["diagnose", "propose_fix", "pause_hitl"]`), and checkpoints `next_node="execute_fix"` to SQLite.
- **`resume_remediation(thread_id, approved, reviewer, max_steps=8)`:**
  - If `approved=False`, appends `rejected_by:<reviewer>` and saves `status="REJECTED"` without calling `restart_service`.
  - If `approved=True`, runs the bounded `execute_fix <-> verify` cycle:
    - Pass 1 (`attempt=1`): calls `restart_service(service=..., flush_cache=False)` -> `verify(ok=False)` -> loops back to `execute_fix`.
    - Pass 2 (`attempt=2`): calls `restart_service(service=..., flush_cache=True)` -> `verify(ok=True)` -> exits to `END` and saves `status="COMPLETED"`.

### 3. Durable HITL & Idempotency (`OpsCheckpointDB`)
- Persists `(thread_id, status, next_node, state_json)` in SQLite table `ops_threads` (`PRIMARY KEY` on `thread_id`).
- Raises `KeyError` if `thread_id` is unknown and `RuntimeError` if `status != "PAUSED_FOR_APPROVAL"` (blocking duplicate approvals or approvals after rejection).

---

## Expected Outcome

Running `ops_graph_agent.py` produces:

```text
Discovered MCP tools: ['read_logs', 'read_metrics', 'restart_service']
Step 1 (Paused): PAUSED_FOR_APPROVAL | trace: ['diagnose', 'propose_fix', 'pause_hitl']
Step 2 (Resumed): COMPLETED | trace: ['diagnose', 'propose_fix', 'pause_hitl', 'execute_fix#1', 'verify(ok=False)', 'execute_fix#2', 'verify(ok=True)']
```

---

## How to Run & Verify

Run the interactive demo:
```bash
python module_07_graphs_mcp_and_hitl/project_mcp_hitl_ops_agent/ops_graph_agent.py
```

Run the unit test suite:
```bash
python -m unittest discover -s module_07_graphs_mcp_and_hitl/project_mcp_hitl_ops_agent -p "test_*.py" -v
```

---

## Extension Challenges
1. **Dynamic Risk-Based Interrupts:** Inspect `risk` from `tools/list` so `OpsGraphAgent` only pauses when the proposed tool has `risk == "high"`, auto-executing `"low"` risk tools.
2. **Audit Log Table:** Add a second SQLite table (`audit_events`) recording `(thread_id, event_type, reviewer, timestamp)` on every pause, approval, rejection, and tool call.
3. **Real `max_steps` Test:** Add a unit test verifying `resume_remediation(..., max_steps=1)` raises `RuntimeError` when the `execute_fix <-> verify` cycle exceeds the recursion limit.
