# Module 15 — State Graphs, MCP & Approvals

Welcome to **Module 15**, where you combine cyclic control flow, decoupled tool protocols, durable SQLite checkpoints, and human-in-the-loop (HITL) safety gates to build **production-grade agentic operations systems**—using **100% Python standard library** with zero external dependencies.

---

## Learning Goals

By the end of this module, you will be able to:

1. Build a LangGraph-style cyclic `StateGraph` engine with state-transition nodes, static and conditional edge routers, an `END` sentinel, self-correction loops, and a strict `max_steps` / `RecursionLimitError` guard.
2. Frame, validate, and dispatch JSON-RPC 2.0 messages (`-32700`, `-32600`, `-32601`, `-32602`) over newline-delimited `io.StringIO` / `stdio` streams.
3. Separate an agent "brain" from sandboxed tool "hands" by implementing an `MCPServer` and `MCPClient` supporting `initialize`, `tools/list`, `tools/call`, and JSON `inputSchema` validation.
4. Pause agents safely before write or destructive actions using fail-safe risk classification, immutable `InterruptRequest` snapshots, unique `uuid.uuid4()` resume tokens, append-only audit logs, and double-resume protection.
5. Integrate all four capabilities with durable `sqlite3` checkpoints so an interrupted ops workflow survives a process restart and resumes cleanly upon human sign-off.

---

## Prerequisites

- **Modules 01–14** completed (variables, collections, functions, error handling, `unittest`, frozen dataclasses, type hints, `json`, `io.StringIO`, `sqlite3` parameterized queries, checkpointing concepts, and hybrid RAG context).
- **Python Version:** Python **3.11+** (verified on Python 3.12.16).
- **Zero External Dependencies:** 100% Python stdlib. Optional `langgraph` and `FastMCP` bridge snippets appear only as commented reference blocks inside `notes_68.md` and `notes_70.md`—neither is imported.

---

## Lessons

| Lesson | Folder | Core Python Concepts | Agentic AI Tie-In |
| :---: | :--- | :--- | :--- |
| **68** | [`lessons/lesson_68_cyclic_state_graphs`](lessons/lesson_68_cyclic_state_graphs/notes_68.md) | Pure transition nodes, static vs. conditional edge routers, `END` sentinel, cycles, `max_steps` guard | Replacing linear chains with self-correcting LangGraph-style workflows |
| **69** | [`lessons/lesson_69_jsonrpc_and_stdio_protocols`](lessons/lesson_69_jsonrpc_and_stdio_protocols/notes_69.md) | JSON-RPC 2.0 envelopes, standard error codes (`-32700`, `-32601`, `-32602`), NDJSON framing over `io.StringIO` / `stdio` | Safe, language-independent agent-to-tool messaging |
| **70** | [`lessons/lesson_70_mcp_servers_and_clients`](lessons/lesson_70_mcp_servers_and_clients/notes_70.md) | MCP lifecycle (`initialize`, `tools/list`, `tools/call`), JSON `inputSchema`, `isError`, decoupled transport seam | Separating the agent "brain" from sandboxed tool "hands" (+ `FastMCP` bridge) |
| **71** | [`lessons/lesson_71_human_in_the_loop_approvals`](lessons/lesson_71_human_in_the_loop_approvals/notes_71.md) | Risk classification, `InterruptRequest` snapshots, pending queue, `uuid.uuid4()` resume tokens, audit log, double-resume guard | Pausing before refunds, SQL writes, and production deploys |

---

## Module Project

- **[`project_mcp_hitl_ops_agent/`](project_mcp_hitl_ops_agent/README.md)** — *Decoupled Ops Agent over MCP with SQLite Checkpoints, Cyclic StateGraph & HITL Approval Gate*
  - Combines NDJSON JSON-RPC 2.0 framing, `OpsMCPServer` + `MCPClient` over a stream transport seam, durable `SQLiteCheckpointStore` (`checkpoints`, `pending_approvals`, `approval_audit`), a cyclic `OpsGraphAgent` (`diagnose -> plan -> [approval_gate] -> execute_tool -> verify -> [retry | finish]`), and cross-instance crash recovery.
  - Verified by an 8-test `unittest` suite using `:memory:` and `tempfile.TemporaryDirectory()` (zero leftover `.db` files).

---

## Run Commands

Run these from the repository root (`learn-python-with-agentic-ai-`):

### Lesson 68 — Cyclic State Graphs
```bash
python3 module_15_graphs_mcp_and_hitl/lessons/lesson_68_cyclic_state_graphs/example_68.py
python3 module_15_graphs_mcp_and_hitl/lessons/lesson_68_cyclic_state_graphs/exercise_68.py
python3 module_15_graphs_mcp_and_hitl/lessons/lesson_68_cyclic_state_graphs/solution_68.py
```

### Lesson 69 — JSON-RPC 2.0 & `stdio` Protocols
```bash
python3 module_15_graphs_mcp_and_hitl/lessons/lesson_69_jsonrpc_and_stdio_protocols/example_69.py
python3 module_15_graphs_mcp_and_hitl/lessons/lesson_69_jsonrpc_and_stdio_protocols/exercise_69.py
python3 module_15_graphs_mcp_and_hitl/lessons/lesson_69_jsonrpc_and_stdio_protocols/solution_69.py
```

### Lesson 70 — MCP Servers & Clients
```bash
python3 module_15_graphs_mcp_and_hitl/lessons/lesson_70_mcp_servers_and_clients/example_70.py
python3 module_15_graphs_mcp_and_hitl/lessons/lesson_70_mcp_servers_and_clients/exercise_70.py
python3 module_15_graphs_mcp_and_hitl/lessons/lesson_70_mcp_servers_and_clients/solution_70.py
```

### Lesson 71 — Human-in-the-Loop (HITL) Approvals
```bash
python3 module_15_graphs_mcp_and_hitl/lessons/lesson_71_human_in_the_loop_approvals/example_71.py
python3 module_15_graphs_mcp_and_hitl/lessons/lesson_71_human_in_the_loop_approvals/exercise_71.py
python3 module_15_graphs_mcp_and_hitl/lessons/lesson_71_human_in_the_loop_approvals/solution_71.py
```

### Module Project — Decoupled Ops Agent over MCP with Checkpoints & HITL
```bash
python3 module_15_graphs_mcp_and_hitl/project_mcp_hitl_ops_agent/ops_graph_agent.py
python3 -m unittest discover -s module_15_graphs_mcp_and_hitl/project_mcp_hitl_ops_agent -p "test_*.py" -v
```
