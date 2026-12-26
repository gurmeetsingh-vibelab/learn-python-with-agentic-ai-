# Project: Typed Multi-Tool Agent SDK

A medium-large capstone project combining every contract pattern from **Module 10** using **100% Python 3.11+ standard library** (zero external packages).

## What It Combines

| Component in `sdk.py` | Module 10 Lesson |
| :--- | :--- |
| Type aliases (`Role`, `JsonDict`, `ToolFn`), `Literal`, `str \| None`, `Message(TypedDict)` | Lesson 46 |
| `@runtime_checkable` `LLMProvider` `Protocol`, `ScriptedLLMProvider`, swappable adapters | Lesson 47 |
| `ActionKind` / `EventKind` `StrEnum`, structured `ValidationError`, strict `validate_action` & `validate_tool_args` (blocks `bool` masquerading as `int`/`float`) | Lesson 48 |
| Parameterized `@registry.tool(...)` decorator with `@wraps`, lazy `agent.stream(goal)` generator yielding `AgentEvent` | Lesson 49 |

## Files

- [`sdk.py`](sdk.py) — Full Typed Multi-Tool Agent SDK and runnable offline demo (`main()`).
- [`test_sdk.py`](test_sdk.py) — 10-test `unittest` suite covering Protocol validation, `@tool` registration & duplicate blocking, schema validation, retry-with-feedback recovery & exhaustion, unknown tool/bad arg feedback, `max_steps` guard, generator laziness, and swappable provider adapters.

## Run Commands

Run from the repository root (`learn-python-with-agentic-ai-`):

```bash
python3 module_10_typing_and_contracts/project_typed_agent_sdk/sdk.py
python3 -m unittest discover -s module_10_typing_and_contracts/project_typed_agent_sdk -p "test_*.py" -v
```
