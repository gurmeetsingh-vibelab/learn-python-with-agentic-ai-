# Module 05 — Collections & Agent Memory

Welcome to **Module 05**, the start of Phase 2 (Data Structures, Functions & Real Engineering). In Modules 01–04 your scripts held one value per variable and concatenated text logs into giant strings. Now you will master Python's four core collections — **lists, tuples, dictionaries, and sets** — and combine them to build real AI agent memory, RBAC permission filters, and tamper-proof audit logs.

---

## Learning Goals

By the end of this module, you will be able to:

1. Build and mutate ordered buffers using lists (`[]`, indexing, `.append()`, `.insert()`, `.pop()`, `.remove()`, `.extend()`, `len()`, `if not items:`).
2. Extract safe sliding windows from conversation history using slicing (`[start:stop]`, `[-N:]`, chained slices), dodge the `-0:` trap, copy safely (`.copy()` / `list()`), and format output with `.join()`.
3. Protect historical action records with immutable tuples (`()`, 1-item `(x,)`), unpack values in assignments and `for` loops, and number rows with `enumerate()`.
4. Model structured messages and lookup tables with dictionaries (`{k: v}`, safe `.get()`, updates, `del`/`.pop()`, `.keys()`, `.values()`, `.items()`).
5. Enforce RBAC tool permissions and deduplicate URLs using sets (`set()` vs `{}`, `.add()`, `.discard()`, $O(1)$ membership, `&`, `-`, `|`, `sorted()`).
6. Combine lists and dictionaries into nested agent memory, navigate optional metadata safely with `.get()` chaining, group into dicts of lists, and filter/sort manually (no `lambda` yet — taught in Lesson 30!).

---

## Prerequisites

- **Modules 01–04** completed (`print()`, variables, data types, arithmetic, `input()`, strings, f-strings, slicing, comparisons, `if`/`elif`/`else`, boolean logic, `for`/`while` loops, `break`/`continue`/loop `else`).
- **Zero-Forward-Reference Rule:** Every `example_XX.py`, `solution_XX.py`, and `memory_manager.py` in this module uses **only** concepts from Modules 01–05 — no `def`, no `lambda`, no `class`, no `try`/`except`, no `import`, no type hints, no comprehensions, and no `if __name__ == "__main__":`. Each lesson also strictly avoids collections introduced in later lessons (no tuples before 23, no dicts before 24, no sets before 25, no nested dicts-of-lists before 26).

---

## Lessons

| Lesson | Folder | Core Python Concepts | Agentic AI Tie-In |
| :---: | :--- | :--- | :--- |
| **21** | [`lessons/lesson_21_lists_basics`](lessons/lesson_21_lists_basics/notes_21.md) | `[]`, indexing, updating, `.append()`, `.insert()`, `.pop()`, `.remove()`, `.extend()`, `len()`, `if not items:` | Storing agent observations & message buffers |
| **22** | [`lessons/lesson_22_list_slicing_and_copying`](lessons/lesson_22_list_slicing_and_copying/notes_22.md) | `[start:stop]`, `[-N:]`, chained slices, `-0:` trap, aliasing vs `.copy()`/`list()`, `.join()` | Sliding-window context with pinned system prompt |
| **23** | [`lessons/lesson_23_tuples_and_unpacking`](lessons/lesson_23_tuples_and_unpacking/notes_23.md) | Immutable `()`, 1-item `(x,)`, assignment & loop unpacking, `enumerate()` | Tamper-proof `(step, tool, outcome)` audit log |
| **24** | [`lessons/lesson_24_dictionaries_basics`](lessons/lesson_24_dictionaries_basics/notes_24.md) | `{k: v}`, `KeyError`, `.get()`, updating/`del`/`.pop()`, `.keys()`, `.values()`, `.items()` | Structured messages & service owner lookup tables |
| **25** | [`lessons/lesson_25_sets_and_permissions`](lessons/lesson_25_sets_and_permissions/notes_25.md) | `set()` vs `{}`, `.add()`, `.discard()`, $O(1)$ lookup, hashability, `-`/`&`/`\|`, `sorted()` | RBAC allowed-tool sets & visited-URL deduplication |
| **26** | [`lessons/lesson_26_nested_collections`](lessons/lesson_26_nested_collections/notes_26.md) | Lists of dicts, dicts of lists, safe `.get()` chaining, manual filtering & sorting | Multi-turn conversation memory with priority & metadata tags |

---

## Module Project

- **[`project_memory_manager/`](project_memory_manager/README.md)** — *Conversation Memory & Sliding-Window Manager*
  - Combines every Module 05 collection in ~91 lines of pure Modules 01–05 Python.
  - Filters requested tools through RBAC permission sets (`&` and `-`), deduplicates fetched sources (`set`), logs decisions in an immutable `(step, tool, outcome)` tuple audit trail, builds a pinned sliding-window context (`[working_history[0]] + ...`), and computes role/priority telemetry dicts.

---

## Run Commands

Run these from the repository root (`learn-python-with-agentic-ai-`):

### Lesson 21 — Lists Basics
```bash
python3 module_05_collections_and_memory/lessons/lesson_21_lists_basics/example_21.py
python3 module_05_collections_and_memory/lessons/lesson_21_lists_basics/exercise_21.py
python3 module_05_collections_and_memory/lessons/lesson_21_lists_basics/solution_21.py
```

### Lesson 22 — List Slicing, Copying & `.join()`
```bash
python3 module_05_collections_and_memory/lessons/lesson_22_list_slicing_and_copying/example_22.py
python3 module_05_collections_and_memory/lessons/lesson_22_list_slicing_and_copying/exercise_22.py
python3 module_05_collections_and_memory/lessons/lesson_22_list_slicing_and_copying/solution_22.py
```

### Lesson 23 — Tuples & Unpacking
```bash
python3 module_05_collections_and_memory/lessons/lesson_23_tuples_and_unpacking/example_23.py
python3 module_05_collections_and_memory/lessons/lesson_23_tuples_and_unpacking/exercise_23.py
python3 module_05_collections_and_memory/lessons/lesson_23_tuples_and_unpacking/solution_23.py
```

### Lesson 24 — Dictionaries Basics
```bash
python3 module_05_collections_and_memory/lessons/lesson_24_dictionaries_basics/example_24.py
python3 module_05_collections_and_memory/lessons/lesson_24_dictionaries_basics/exercise_24.py
python3 module_05_collections_and_memory/lessons/lesson_24_dictionaries_basics/solution_24.py
```

### Lesson 25 — Sets & Permissions
```bash
python3 module_05_collections_and_memory/lessons/lesson_25_sets_and_permissions/example_25.py
python3 module_05_collections_and_memory/lessons/lesson_25_sets_and_permissions/exercise_25.py
python3 module_05_collections_and_memory/lessons/lesson_25_sets_and_permissions/solution_25.py
```

### Lesson 26 — Nested Collections
```bash
python3 module_05_collections_and_memory/lessons/lesson_26_nested_collections/example_26.py
python3 module_05_collections_and_memory/lessons/lesson_26_nested_collections/exercise_26.py
python3 module_05_collections_and_memory/lessons/lesson_26_nested_collections/solution_26.py
```

### Module Project — Conversation Memory & Sliding-Window Manager
```bash
python3 module_05_collections_and_memory/project_memory_manager/memory_manager.py
python3 module_05_collections_and_memory/project_memory_manager/check_project.py
```
