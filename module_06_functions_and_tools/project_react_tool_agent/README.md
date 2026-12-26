# Module 06 Project — Tool-Dispatching ReAct Support Agent

This medium project ties together **everything from Modules 01–06** into a clean, bounded **ReAct (Think–Act–Observe)** support agent — using pure functions, a dynamic Tool Registry, RBAC permission sets, sliding-window memory with a token budgeter, and JSON tool-call payloads.

---

## Features

1. **Pure Diagnostic Tools** (`check_health`, `lookup_billing`, `search_runbook`) with clear docstrings.
2. **Dynamic Tool Registry & RBAC Gate** (`TOOL_REGISTRY` dict + `DEFAULT_ALLOWED_TOOLS` set) — replaces giant `if/elif` chains and blocks unauthorized tools like `delete_db`.
3. **Sliding-Window Memory & Token Budgeter** (`build_context_window`) — pins the system prompt, keeps the most recent `max_recent` turns, and drops oldest entries until total estimated tokens fit inside `max_tokens`.
4. **JSON Tool Calls & Bounded ReAct Loop** (`parse_tool_call` + `run_agent_session`) — parses planner decisions with `json.loads()`, executes permitted tools, appends observations, stops cleanly on `"done": true` or `max_steps`, and outputs a pretty JSON audit trace with `json.dumps(..., indent=2)`.

## Zero-Forward-Reference Constraints

`react_agent.py` uses **only** Modules 01–06 concepts plus `import json`:
- No `class`, `try`/`except`, `pathlib`, decorators (`@`), `yield`, `async`, `if __name__ == "__main__":`, or type hints.

---

## Run Commands

Run from the repository root (`learn-python-with-agentic-ai-`):

```bash
python3 module_06_functions_and_tools/project_react_tool_agent/react_agent.py
python3 module_06_functions_and_tools/project_react_tool_agent/check_project.py
```
