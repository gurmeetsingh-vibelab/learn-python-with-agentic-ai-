# Module 09 — Classes & Agent State

Welcome to **Module 09**, the opening module of Phase 3 (Modern Typed Python, APIs & Concurrency). In Modules 01–08 you built variables, prompts, routing rules, loops, collections, ReAct tool loops, sandboxed file tools, logging, and automated tests. Now you will bundle **data and behavior cleanly** into Python classes, protect invariants with `@property`, assemble agents via composition, model records with `@dataclass`, and create tamper-proof JSON-ready snapshots.

---

## Learning Goals

By the end of this module, you will be able to:

1. Define classes with `__init__`, `self`, instance attributes, methods, and shared class attributes without falling into the instance-shadowing trap.
2. Protect internal state using the `_private` naming convention, `@property` getters/setters with validation, and defensive copies.
3. Assemble agents using **composition over inheritance** ("has-a" instead of "is-a") so memory, tools, and budgets stay modular and testable.
4. Model structured agent records (`Message`, `ToolResult`, `AgentState`) concisely with `@dataclass`, required-before-default ordering, and `field(default_factory=...)`.
5. Build immutable audit trails and resumable state snapshots with `@dataclass(frozen=True)`, `FrozenInstanceError`, `dataclasses.replace()`, and `dataclasses.asdict()`.

---

## Prerequisites

- **Modules 01–08** completed (variables, strings, conditionals, loops, lists/dicts/tuples/sets, functions, `json`, `pathlib.Path`, `tempfile`, exceptions, logging, and `unittest`).
- **Typing Scope Note:** Only simple field annotations (`str`, `int`, `bool`, `list[...]`, `dict[str, str]`, `tuple[...]`) appear inside `@dataclass` definitions here because dataclasses require annotations. Unions (`str | None`), `Literal`, `Callable`, and `Protocol` arrive in **Module 10**.
- **100% Offline Stdlib:** Every lesson and project test runs offline using Python 3.12's standard library (`dataclasses`, `json`, `pathlib`, `tempfile`, `unittest`).

---

## Lessons

| Lesson | Folder | Core Python Concepts | Agentic AI Tie-In |
| :---: | :--- | :--- | :--- |
| **42** | [`lessons/lesson_42_classes_objects_and_init`](lessons/lesson_42_classes_objects_and_init/notes_42.md) | `class`, instances/objects, `__init__`, `self`, methods, class vs. instance attributes | Budget counters & isolated agent sessions |
| **43** | [`lessons/lesson_43_encapsulation_and_composition`](lessons/lesson_43_encapsulation_and_composition/notes_43.md) | `_private` convention, `@property` getter/setter validation, composition over inheritance | Assembling `AgentRunner` from `MemoryStore`, `ToolRegistry`, and `StepBudget` |
| **44** | [`lessons/lesson_44_dataclasses_and_default_factory`](lessons/lesson_44_dataclasses_and_default_factory/notes_44.md) | `@dataclass`, auto `__init__`/`__repr__`/`__eq__`, required before defaults, `default_factory`, nesting | Structured `Message`, `ToolResult`, and `AgentState` |
| **45** | [`lessons/lesson_45_frozen_dataclasses_and_snapshots`](lessons/lesson_45_frozen_dataclasses_and_snapshots/notes_45.md) | `@dataclass(frozen=True)`, `FrozenInstanceError`, `replace()`, `asdict()` | Immutable audit events & resumable JSON state snapshots |

---

## Module Project

- **[`project_stateful_agent_core/`](project_stateful_agent_core/README.md)** — *Object-Oriented Agent State & Session Manager*
  - Combines `Message`, `ToolResult`, `AuditEvent`, `AgentState`, `SessionSnapshot`, `BudgetGuard`, `MemoryStore`, `ToolRegistry`, and `AgentSession` into one clean, offline, JSON-resumable agent core.
  - Backed by a 12-test `unittest` suite verifying encapsulation, composition, `default_factory` isolation, immutability, budget exhaustion, and disk snapshot round-trips.

---

## Run Commands

Run these from the repository root (`learn-python-with-agentic-ai-`):

### Lesson 42 — Classes, Objects, `__init__` & `self`
```bash
python3 module_09_classes_and_agent_state/lessons/lesson_42_classes_objects_and_init/example_42.py
python3 module_09_classes_and_agent_state/lessons/lesson_42_classes_objects_and_init/exercise_42.py
python3 module_09_classes_and_agent_state/lessons/lesson_42_classes_objects_and_init/solution_42.py
```

### Lesson 43 — Encapsulation & Composition
```bash
python3 module_09_classes_and_agent_state/lessons/lesson_43_encapsulation_and_composition/example_43.py
python3 module_09_classes_and_agent_state/lessons/lesson_43_encapsulation_and_composition/exercise_43.py
python3 module_09_classes_and_agent_state/lessons/lesson_43_encapsulation_and_composition/solution_43.py
```

### Lesson 44 — `@dataclass` & `default_factory`
```bash
python3 module_09_classes_and_agent_state/lessons/lesson_44_dataclasses_and_default_factory/example_44.py
python3 module_09_classes_and_agent_state/lessons/lesson_44_dataclasses_and_default_factory/exercise_44.py
python3 module_09_classes_and_agent_state/lessons/lesson_44_dataclasses_and_default_factory/solution_44.py
```

### Lesson 45 — Frozen Dataclasses & Snapshots
```bash
python3 module_09_classes_and_agent_state/lessons/lesson_45_frozen_dataclasses_and_snapshots/example_45.py
python3 module_09_classes_and_agent_state/lessons/lesson_45_frozen_dataclasses_and_snapshots/exercise_45.py
python3 module_09_classes_and_agent_state/lessons/lesson_45_frozen_dataclasses_and_snapshots/solution_45.py
```

### Module Project — Object-Oriented Agent State & Session Manager
```bash
python3 module_09_classes_and_agent_state/project_stateful_agent_core/agent_core.py
python3 -m unittest discover -s module_09_classes_and_agent_state/project_stateful_agent_core -p "test_*.py" -v
```
