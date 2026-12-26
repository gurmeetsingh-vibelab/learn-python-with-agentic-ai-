# Module 10 — Typing, Protocols & Validation

Welcome to **Module 10**, where you turn working agent scripts into **strict, self-documenting, swappable contracts**. Using **100% Python 3.11+ standard library** (zero external packages), you will learn modern type hints, `Protocol` interfaces, runtime schema validation with retry-with-feedback, `@tool` decorators, and lazy event generators.

---

## Learning Goals

By the end of this module, you will be able to:

1. Annotate tool signatures, messages, and agent state with `str | None`, `list[...]`, `dict[str, object]`, `Literal[...]`, `Callable[...]`, `TypedDict`, and Python 3.11+ type aliases.
2. Design swappable `LLMProvider` interfaces with `typing.Protocol` + `@runtime_checkable` and shared tool base classes with `abc.ABC` + `@abstractmethod`.
3. Validate untrusted LLM JSON outputs at runtime using `StrEnum`, structured `ValidationError`, and retry-with-error-feedback loops (plus recognize the optional `pydantic.BaseModel` equivalent).
4. Build closures, `@wraps`-safe decorators, parameterized `@tool(name=..., desc=...)` registries, and lazy `yield`/`next()` step-event generators.
5. Ship a complete, unit-tested **Typed Multi-Tool Agent SDK** combining all four patterns.

---

## Prerequisites

- **Modules 01–09** completed (variables, strings, control flow, loops, collections, functions, `json`, `try`/`except`/`raise`, `unittest`, classes, inheritance, `@dataclass`).
- **Python 3.11+** (uses `StrEnum`, `str | None`, built-in generics, and assignment-style type aliases like `ToolFn = Callable[...]`).
- **Zero External Dependencies:** Everything runs with Python's standard library alone.

---

## Lessons

| Lesson | Folder | Core Python Concepts | Agentic AI Tie-In |
| :---: | :--- | :--- | :--- |
| **46** | [`lessons/lesson_46_type_hints_unions_and_literals`](lessons/lesson_46_type_hints_unions_and_literals/notes_46.md) | `str \| None`, `list[str]`, `dict[str, object]`, `Literal`, `Callable`, `TypedDict`, type aliases, runtime non-enforcement | Explicit tool & state contracts |
| **47** | [`lessons/lesson_47_protocols_and_abcs`](lessons/lesson_47_protocols_and_abcs/notes_47.md) | `typing.Protocol`, `...`, structural subtyping, `@runtime_checkable`, `abc.ABC`, `@abstractmethod`, dependency injection | Swappable `MockLLMProvider` ↔ OpenAI/Gemini/Anthropic adapters |
| **48** | [`lessons/lesson_48_schema_validation_and_retries`](lessons/lesson_48_schema_validation_and_retries/notes_48.md) | `Enum`/`StrEnum`, runtime validators, structured `ValidationError`, retry-with-feedback, optional `pydantic` preview | Validating LLM JSON & self-correcting broken fields |
| **49** | [`lessons/lesson_49_closures_decorators_and_generators`](lessons/lesson_49_closures_decorators_and_generators/notes_49.md) | Closures, `nonlocal`, decorators, `functools.wraps`, parameterized `@tool(...)`, `yield` & `next()` | Building your own `@tool` decorator & lazy step-event generator |

---

## Module Project

- **[`project_typed_agent_sdk/`](project_typed_agent_sdk/README.md)** — *Typed Multi-Tool Agent SDK*
  - Combines type aliases, `@runtime_checkable LLMProvider` Protocol, `StrEnum` + `ValidationError` runtime validators, parameterized `@registry.tool(...)` decorator, retry-with-error-feedback loop, and lazy `agent.stream(goal)` event generator.
  - Includes a 10-test `unittest` suite covering every contract, edge case, retry path, `max_steps` ceiling, and lazy generator behavior.

---

## Run Commands

Run these from the repository root (`learn-python-with-agentic-ai-`):

### Lesson 46 — Type Hints, Unions & `Literal`
```bash
python3 module_10_typing_and_contracts/lessons/lesson_46_type_hints_unions_and_literals/example_46.py
python3 module_10_typing_and_contracts/lessons/lesson_46_type_hints_unions_and_literals/exercise_46.py
python3 module_10_typing_and_contracts/lessons/lesson_46_type_hints_unions_and_literals/solution_46.py
```

### Lesson 47 — `Protocol` & ABCs
```bash
python3 module_10_typing_and_contracts/lessons/lesson_47_protocols_and_abcs/example_47.py
python3 module_10_typing_and_contracts/lessons/lesson_47_protocols_and_abcs/exercise_47.py
python3 module_10_typing_and_contracts/lessons/lesson_47_protocols_and_abcs/solution_47.py
```

### Lesson 48 — Schema Validation, `StrEnum` & Retry-with-Feedback
```bash
python3 module_10_typing_and_contracts/lessons/lesson_48_schema_validation_and_retries/example_48.py
python3 module_10_typing_and_contracts/lessons/lesson_48_schema_validation_and_retries/exercise_48.py
python3 module_10_typing_and_contracts/lessons/lesson_48_schema_validation_and_retries/solution_48.py
```

### Lesson 49 — Closures, Decorators & Generators
```bash
python3 module_10_typing_and_contracts/lessons/lesson_49_closures_decorators_and_generators/example_49.py
python3 module_10_typing_and_contracts/lessons/lesson_49_closures_decorators_and_generators/exercise_49.py
python3 module_10_typing_and_contracts/lessons/lesson_49_closures_decorators_and_generators/solution_49.py
```

### Module Project — Typed Multi-Tool Agent SDK
```bash
python3 module_10_typing_and_contracts/project_typed_agent_sdk/sdk.py
python3 -m unittest discover -s module_10_typing_and_contracts/project_typed_agent_sdk -p "test_*.py" -v
```
