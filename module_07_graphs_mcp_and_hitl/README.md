# Module 07: Stateful Agent Graphs, MCP Servers & Human-in-the-Loop

**Level:** Advanced -> Enterprise  
**Prerequisites:** Modules 01–06  
**Zero external packages required** (implements the exact architectural patterns behind `LangGraph` and `FastMCP`)

## What You Will Learn

Simple `while` loops break down when enterprise agents need **non-linear recovery branches**, **isolated tool servers**, and **human approvals that pause for hours and resume cleanly**:

1. **Cyclic State Graphs (`StateGraph` Architecture)** ([Lesson 19](lessons/lesson_19_cyclic_state_graphs_and_routers/notes_19.md))
   - Modeling agent workflows as graphs of pure state-transition nodes, conditional edge routers, and cycle/recursion guards.
2. **Model Context Protocol (MCP) — Decoupled Tool Servers** ([Lesson 20](lessons/lesson_20_mcp_tool_servers_and_jsonrpc/notes_20.md))
   - Building JSON-RPC 2.0 tool servers with `@tool` registration (`tools/list`, `tools/call`) so tools run independently from the agent brain.
3. **Human-in-the-Loop (HITL) Interrupts & Approvals** ([Lesson 21](lessons/lesson_21_human_in_the_loop_interrupts_and_resume/notes_21.md))
   - Snapshotting state before high-risk actions, pausing execution, and resuming cleanly after human approval or rejection.

## Module Project

- **[Decoupled Ops Agent over MCP with State Graph & HITL Gate](project_mcp_hitl_ops_agent/README.md)**
  - Build a production-style Ops Remediation Agent that executes cyclic graph steps, calls read/write tools over a decoupled MCP server, checkpoints state to SQLite, and pauses for human approval before executing risky restarts or rollbacks.
