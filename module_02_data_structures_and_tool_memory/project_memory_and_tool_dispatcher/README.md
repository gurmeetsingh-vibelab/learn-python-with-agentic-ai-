# Module 02 Project: Tool-Dispatching Agent with Working Memory & Token Budgeter

## Goal
Build an agent runtime component combining:
1. **Dynamic Tool Registry (`dict`)** mapping tool names to Python functions.
2. **RBAC Permission Guard (`set`)** restricting which tools a given role may invoke.
3. **JSON Payload Dispatcher (`json`)** handling valid, malformed, unknown, and unauthorized tool requests cleanly.
4. **Budget-Aware Working Memory (`list` + comprehensions)** keeping the system prompt pinned while fitting recent messages within a token budget.
5. **Immutable Audit Trail (`tuple`)** logging `(step, tool_name, status)`.

## Run the Project
```bash
python module_02_data_structures_and_tool_memory/project_memory_and_tool_dispatcher/dispatcher.py
```

## Run the Tests
```bash
python -m unittest discover -s module_02_data_structures_and_tool_memory/project_memory_and_tool_dispatcher -p "test_*.py" -v
```
