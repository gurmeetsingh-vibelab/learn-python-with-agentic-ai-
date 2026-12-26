# Project: Decoupled Ops Agent over MCP with Checkpoints & HITL

This capstone project for **Module 15** brings together every building block from Lessons 68–71 (plus SQLite durability from Module 13) inside a single zero-dependency Python module: [`ops_graph_agent.py`](ops_graph_agent.py).

---

## Architecture

```text
  diagnose ──▶ plan ──(read_only)──────────────────────▶ execute_tool ──▶ verify ──(ok)──▶ finish ──▶ END
                 │                                            ▲              │
                 └──(write / destructive)──▶ approval_gate    │          (retry)
                                                │             │              │
                                       [SQLite Checkpoint]    │              └──▶ plan
                                       [resume_token UUID]    │
                                                │             │
                                   resume(approved=True) ─────┘
                                   resume(approved=False) ───────────────────────────────▶ finish ──▶ END
```

Every tool call travels from `OpsGraphAgent` → `MCPClient` → NDJSON JSON-RPC 2.0 frame → `OpsMCPServer`—zero direct function calls between the agent brain and tool implementations.

---

## Key Components

| Component | Responsibility |
| :--- | :--- |
| `encode_frame` / `decode_frame` | Compact newline-delimited JSON-RPC 2.0 message framing. |
| `OpsMCPServer` | Sandboxed tool server (`check_service`, `query_metrics`, `restart_service`, `issue_refund`, `deploy_prod`) with JSON `inputSchema` validation, risk annotations, and `serve_stdio(...)`. |
| `MCPClient` | Decoupled client talking strictly via a string transport seam, caching tool risk annotations, and failing safe to `"destructive"` for unknown tools. |
| `SQLiteCheckpointStore` | Durable parameterized SQLite store with three tables: `checkpoints`, `pending_approvals`, and `approval_audit`. |
| `OpsGraphAgent` | Cyclic `StateGraph` orchestrator with `max_steps` / `RecursionLimitError` guard, HITL pause/interrupt, single-use `resume_token` approval/rejection, double-resume protection, and cross-instance crash recovery. |

---

## Test Coverage (`test_ops_graph_agent.py`)

- Read-only queries auto-execute end-to-end without pausing or writing audit records.
- Write actions (`restart_service`) pause before side effects, then resume and execute once approved.
- Destructive actions (`deploy_prod`) skip execution when rejected and write an immutable audit entry.
- Double-resume raises `DoubleResumeError`; unknown tokens raise `UnknownResumeTokenError`.
- Cross-instance crash recovery persists state to a temporary SQLite DB, closes the first agent, opens a fresh agent instance, and resumes cleanly.
- Cyclic self-correction retries when verification fails and raises `RecursionLimitError` past `max_steps`.
- JSON-RPC / MCP protocol error codes (`-32700`, `-32601`, `-32602`), schema `isError=True`, and `serve_stdio(...)` framing.
- Unknown tools fail safe as `"destructive"`.

---

## Run Commands

Run from the repository root (`learn-python-with-agentic-ai-`):

```bash
python3 module_15_graphs_mcp_and_hitl/project_mcp_hitl_ops_agent/ops_graph_agent.py
python3 -m unittest discover -s module_15_graphs_mcp_and_hitl/project_mcp_hitl_ops_agent -p "test_*.py" -v
```

*(Both the demo and test suite use `:memory:` or `tempfile.TemporaryDirectory()`, leaving zero stray `.db` files behind.)*
