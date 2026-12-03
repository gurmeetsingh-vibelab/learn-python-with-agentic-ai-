# Module 04 Project: Typed Multi-Tool Agent SDK

## Goal
Assemble a clean, production-style Python Agent SDK combining:
1. **Explicit `@dataclass` Domain Models:** `Message`, `AgentAction`, `ToolSpec`, `AgentState`, and `AgentReport`.
2. **Swappable `LLMProvider` `Protocol`:** Decouples the agent runtime from any specific model vendor (`ScriptedLLMProvider`, `HeuristicLLMProvider`, or future real API adapters).
3. **Strict Tool Contracts & Schema Validation:** Validates LLM JSON action payloads and tool arguments at runtime, feeding validation errors back into `AgentState` so the model can self-correct on the next step.
4. **Automated `unittest` Suite:** Tests provider swapping, schema self-correction, unknown tool recovery, and `max_steps` caps.

## Run the Project
```bash
python module_04_oop_typing_and_contracts/project_typed_agent_sdk/sdk.py
```

## Run the Tests
```bash
python -m unittest discover -s module_04_oop_typing_and_contracts/project_typed_agent_sdk -p "test_*.py" -v
```
