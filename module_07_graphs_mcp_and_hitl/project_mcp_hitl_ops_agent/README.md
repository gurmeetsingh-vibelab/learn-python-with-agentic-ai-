# Module 07 Project: Decoupled Ops Agent over MCP with State Graph & HITL Gate

## Goal
Combine **Cyclic State Graphs**, **MCP JSON-RPC Tool Servers**, **SQLite Checkpointing**, and **Human-in-the-Loop (HITL) Interrupts** into one cohesive Ops Agent:
1. **MCP Server (`OpsMCPServer`):** Exposes read-only diagnostic tools (`read_logs`, `read_metrics`) and high-risk remediation tools (`restart_service`) over JSON-RPC 2.0 (`tools/list`, `tools/call`).
2. **Cyclic State Graph (`diagnose -> propose_fix -> approval_gate -> execute_fix -> verify`):** Loops back to `execute_fix` once if the first verification detects lingering cache errors.
3. **HITL Pause & SQLite Resume:** Automatically interrupts before `restart_service`, persists state to SQLite, and resumes cleanly on human approval or cancels cleanly on rejection.

## Run the Project
```bash
python module_07_graphs_mcp_and_hitl/project_mcp_hitl_ops_agent/ops_graph_agent.py
```

## Run the Tests
```bash
python -m unittest discover -s module_07_graphs_mcp_and_hitl/project_mcp_hitl_ops_agent -p "test_*.py" -v
```
