# Module 04 Project: Typed Multi-Tool Agent SDK

## 1. Problem Statement & What We Are Building
Untyped dictionary-based agents break easily in production: a misspelled key, a hardcoded vendor client, or a malformed LLM JSON response crashes the entire workflow.

In this project, you assemble a clean, extensible **Typed Multi-Tool Agent SDK** combining all three pillars of Module 04:
- **Explicit `@dataclass` Domain Models (Lesson 10):** `Message`, `ToolSpec`, `AgentState`, and `AgentReport` keep conversation history, tool registrations, step budgets, and final reports strongly typed.
- **Swappable `LLMProvider` `Protocol` (Lesson 11):** `TypedAgent` depends only on the `LLMProvider` interface (`complete(messages) -> str`), letting you swap `ScriptedLLMProvider`, `HeuristicLLMProvider`, or a real cloud LLM adapter with zero changes to the runtime loop.
- **Strict Runtime Schema Validation & Self-Correction (Lesson 12):** `parse_and_validate_action()` validates every LLM JSON payload and feeds `SCHEMA_ERROR`, `TOOL_ERROR`, and `ARGS_ERROR` observations back into `AgentState.messages` so the model can self-correct on the next step.

---

## 2. Architecture & Execution Flow

```text
TypedAgent(llm: LLMProvider, tools: list[ToolSpec], system_prompt: str)
   │
   ▼
AgentState(goal, max_steps, messages=[system, user])
   │
   ▼
┌──▶ [while state.steps < state.max_steps]
│       │
│       ├── 1. raw_reply = llm.complete(state.messages)
│       │
│       ├── 2. parse_and_validate_action(raw_reply)
│       │       ├── JSONDecodeError / ValueError ──▶ append SCHEMA_ERROR ──┐
│       │       ├── action_type == "final"       ──▶ return AgentReport(completed=True)
│       │       └── action_type == "tool_call"
│       │             ├── Unknown tool           ──▶ append TOOL_ERROR ────┤
│       │             ├── Missing required_args  ──▶ append ARGS_ERROR ────┤
│       │             └── Valid call             ──▶ spec.handler(args) ──┘
│       │                                            + append tool_history & Message
└───────┘
   │
   ▼ (if max_steps reached)
AgentReport(completed=False, final_answer="Stopped: max_steps reached...")
```

---

## 3. SDK Components & Contracts

### Core Data Models & Protocols
| Component | Kind | Responsibility |
| :--- | :--- | :--- |
| `Message` | `@dataclass` | One turn with `role: Literal["system", "user", "assistant", "tool"]` and `content: str` |
| `ToolSpec` | `@dataclass` | Tool contract: `name`, `description`, `required_args: tuple[str, ...]`, and `handler` |
| `AgentState` | `@dataclass` | Mutable run state (`goal`, `max_steps`, `steps`, `messages`, `tool_history`) |
| `AgentReport` | `@dataclass` | Structured run outcome (`final_answer`, `steps_used`, `completed`, `tool_history`) |
| `LLMProvider` | `Protocol` | Structural interface requiring `complete(self, messages: list[Message]) -> str` |
| `ScriptedLLMProvider` | Test Double | Returns pre-scripted JSON replies in FIFO order (with defensive `list(...)` copy) |
| `HeuristicLLMProvider` | Local Provider | Rule-based offline provider that calls `check_service` first, then returns `"final"` |

### Runtime Validation & Error Recovery Contracts
| Condition | Error Prefix Fed to `AgentState.messages` | Effect |
| :--- | :--- | :--- |
| Broken JSON or invalid `"type"` / fields | `SCHEMA_ERROR: ...` | Consumes 1 step; LLM repairs JSON on next turn |
| Unregistered tool name | `TOOL_ERROR: Unknown tool '...'` | Consumes 1 step; LLM picks a valid tool or finishes |
| Missing key in `spec.required_args` | `ARGS_ERROR: Missing required args ...` | Consumes 1 step; LLM supplies missing arguments |

---

## 4. Expected Outcome (Sample Run)

Running `sdk.py` executes two demos—first a self-correcting `ScriptedLLMProvider` recovering from `"{bad json"`, then a swapped `HeuristicLLMProvider`:

```text
=== DEMO 1: SELF-CORRECTING SCRIPTED PROVIDER ===
AgentReport(final_answer='Billing service verified healthy.', steps_used=3, completed=True, tool_history=['check_service'])

=== DEMO 2: SWAPPED HEURISTIC PROVIDER ===
AgentReport(final_answer="Resolved using evidence: Service 'checkout' is healthy (p95=45ms).", steps_used=2, completed=True, tool_history=['check_service'])
```

---

## 5. How to Run & Verify

### Run the SDK Demo
```bash
python module_04_oop_typing_and_contracts/project_typed_agent_sdk/sdk.py
```

### Run the Automated Unit Tests (4 test cases)
```bash
python -m unittest discover -s module_04_oop_typing_and_contracts/project_typed_agent_sdk -p "test_*.py" -v
```
The test suite in [test_sdk.py](test_sdk.py) verifies:
1. Recovery from invalid JSON and missing required tool arguments (`SCHEMA_ERROR` + `ARGS_ERROR`).
2. Graceful handling of unknown tool names (`TOOL_ERROR`) without crashing.
3. End-to-end execution with the swappable `HeuristicLLMProvider`.
4. Strict enforcement of `max_steps` returning `AgentReport(completed=False, ...)`.

---

## 6. Extension Challenges (Try After Passing Tests)
1. Add a second `ToolSpec` (e.g., `lookup_billing` with `required_args=("account_id",)`) in `build_default_tools()` and write a unit test exercising it.
2. Add a `tool_call_budget` or reject `bool` values inside a typed numeric tool argument using the `isinstance(x, bool)` guard from Lesson 12.
3. Implement a `RecordingLLMProvider` wrapper that delegates to any `LLMProvider` while logging every prompt sent to `complete()`.
