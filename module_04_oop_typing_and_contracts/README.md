# Module 04: OOP, Dataclasses, Protocols & Typed Tool Contracts

**Level:** Intermediate  
**Prerequisites:** Modules 01, 02, and 03  
**Zero external packages required** (mirrors `pydantic` & modern SDK patterns)

## What You Will Learn

As agents grow from 50-line scripts into real SDKs, untyped dictionaries (`state["msgs"][0]["txt"]`) quickly cause bugs. This module teaches clean Object-Oriented and Typed Python for agent architectures:

1. **Classes, Dataclasses & Agent State Objects** ([Lesson 10](lessons/lesson_10_classes_dataclasses_and_agent_state/notes_10.md))
   - Understanding `class`, `self`, `__init__`, and `@dataclass` to model `Message` and `AgentState` cleanly.
2. **Protocols & Swappable LLM / Tool Providers** ([Lesson 11](lessons/lesson_11_protocols_and_swappable_providers/notes_11.md))
   - Using `typing.Protocol` and dependency injection so you can swap `MockLLMProvider` for `OpenAI`/`Gemini` without rewriting your agent loop.
3. **Type Hints, `Literal` & Strict Schema Validation** ([Lesson 12](lessons/lesson_12_typing_and_schema_validation/notes_12.md))
   - Validating LLM JSON outputs at runtime and feeding validation errors back so the agent self-corrects.

## Module Project

- **[Typed Multi-Tool Agent SDK](project_typed_agent_sdk/README.md)**
  - Build a clean, extensible agent SDK using `@dataclass` state models, a swappable `LLMProvider` `Protocol`, typed tool contracts, and automatic schema-error self-correction.
