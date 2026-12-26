# Module 06 — Functions & The ReAct Tool Loop

Welcome to **Module 06**! You already know variables, text, decisions, bounded loops, and collections (Modules 01–05). Now you will package your code into clean, reusable, testable **functions**, wire them into a dynamic **Tool Registry**, filter memory with **comprehensions**, parse **JSON** tool calls, and build your very first **Think–Act–Observe (ReAct) AI Agent**.

---

## Learning Goals

By the end of this module, you will be able to:

1. Define reusable, well-documented functions with `def`, docstrings (`"""..."""`), `return`, and `None`.
2. Write safe, flexible signatures using positional/keyword arguments, default values, tuple unpacking, `items=None` (avoiding the mutable default trap), and `*args`/`**kwargs`.
3. Keep agent tools predictable, replayable, and testable with local scope and pure explicit-state functions.
4. Build a dynamic **Tool Registry** dictionary using first-class functions (no `()`), callbacks, and `lambda` sorting.
5. Clean, filter, and budget agent observations with list/dict/set comprehensions and generator expressions (`sum`, `any`, `all`).
6. Decode and format structured tool-call payloads with `import json` (`json.loads()`, `json.dumps(indent=2)`) inside a bounded **ReAct** loop.

---

## Prerequisites

- **Modules 01–05** completed (`print()`, variables, data types, f-strings, `if`/`elif`/`else`, `while`/`for` step guards, lists, slicing, tuples, dictionaries, sets, nested collections).
- **Zero-Forward-Reference Rule:** Every `example_XX.py`, `solution_XX.py`, and `react_agent.py` in this module uses **only** concepts from Modules 01–06:
  - No `class`, `try`/`except`, `pathlib`, decorators (`@`), `yield` generators (only inline generator expressions inside `sum`/`any`/`all` in Lesson 31), `async`, `if __name__ == "__main__":`, or type hints.
  - **Lessons 27–31** use **zero** `import` statements; **Lesson 32** and the module project introduce `import json`.

---

## Lessons

| Lesson | Folder | Core Python Concepts | Agentic AI Tie-In |
| :---: | :--- | :--- | :--- |
| **27** | [`lessons/lesson_27_defining_functions`](lessons/lesson_27_defining_functions/notes_27.md) | `def`, parameters vs arguments, docstrings, `return` vs `print()`, `None` | Packaging checks as callable, self-documenting agent tools |
| **28** | [`lessons/lesson_28_arguments_defaults_and_returns`](lessons/lesson_28_arguments_defaults_and_returns/notes_28.md) | Positional/keyword args, defaults, tuple returns, mutable default trap, `*args`/`**kwargs` | Configurable tools & returning `(action, target)` decisions |
| **29** | [`lessons/lesson_29_scope_and_pure_functions`](lessons/lesson_29_scope_and_pure_functions/notes_29.md) | Local vs global scope, avoiding `global` mutation, pure vs side-effect | Predictable, replayable, testable agent tools |
| **30** | [`lessons/lesson_30_first_class_functions_and_lambdas`](lessons/lesson_30_first_class_functions_and_lambdas/notes_30.md) | Functions as values, dispatch dicts, callbacks, `lambda`, `sorted(key=...)` | Dynamic **Tool Registry** replacing giant `if/elif` chains |
| **31** | [`lessons/lesson_31_comprehensions_and_transforms`](lessons/lesson_31_comprehensions_and_transforms/notes_31.md) | List/dict/set comprehensions, `if` filters, generator expressions, readability rule | Filtering observations & pruning memory to fit token budgets |
| **32** | [`lessons/lesson_32_json_and_the_react_loop`](lessons/lesson_32_json_and_the_react_loop/notes_32.md) | `import json`, `json.loads()`, `json.dumps(indent=2)`, JSON ↔ Python types | Structured JSON tool calls & bounded **ReAct** loop |

---

## Module Project

- **[`project_react_tool_agent/`](project_react_tool_agent/README.md)** — *Tool-Dispatching ReAct Support Agent* (~139 lines)
  - Pure diagnostic tools (`check_health`, `lookup_billing`, `search_runbook`) registered in `TOOL_REGISTRY` with an RBAC `allowed_tools` set.
  - Sliding-window memory & token budgeter (`build_context_window`) pinning the system prompt and pruning oldest entries.
  - JSON tool-call parsing and bounded Think–Act–Observe loop outputting a pretty serialized JSON audit report.

---

## Run Commands

Run these from the repository root (`learn-python-with-agentic-ai-`):

### Lesson 27 — Defining Functions
```bash
python3 module_06_functions_and_tools/lessons/lesson_27_defining_functions/example_27.py
python3 module_06_functions_and_tools/lessons/lesson_27_defining_functions/exercise_27.py
python3 module_06_functions_and_tools/lessons/lesson_27_defining_functions/solution_27.py
```

### Lesson 28 — Arguments, Defaults & Tuple Returns
```bash
python3 module_06_functions_and_tools/lessons/lesson_28_arguments_defaults_and_returns/example_28.py
python3 module_06_functions_and_tools/lessons/lesson_28_arguments_defaults_and_returns/exercise_28.py
python3 module_06_functions_and_tools/lessons/lesson_28_arguments_defaults_and_returns/solution_28.py
```

### Lesson 29 — Scope & Pure Functions
```bash
python3 module_06_functions_and_tools/lessons/lesson_29_scope_and_pure_functions/example_29.py
python3 module_06_functions_and_tools/lessons/lesson_29_scope_and_pure_functions/exercise_29.py
python3 module_06_functions_and_tools/lessons/lesson_29_scope_and_pure_functions/solution_29.py
```

### Lesson 30 — First-Class Functions & `lambda`
```bash
python3 module_06_functions_and_tools/lessons/lesson_30_first_class_functions_and_lambdas/example_30.py
python3 module_06_functions_and_tools/lessons/lesson_30_first_class_functions_and_lambdas/exercise_30.py
python3 module_06_functions_and_tools/lessons/lesson_30_first_class_functions_and_lambdas/solution_30.py
```

### Lesson 31 — Comprehensions & Transforms
```bash
python3 module_06_functions_and_tools/lessons/lesson_31_comprehensions_and_transforms/example_31.py
python3 module_06_functions_and_tools/lessons/lesson_31_comprehensions_and_transforms/exercise_31.py
python3 module_06_functions_and_tools/lessons/lesson_31_comprehensions_and_transforms/solution_31.py
```

### Lesson 32 — JSON & The ReAct Loop
```bash
python3 module_06_functions_and_tools/lessons/lesson_32_json_and_the_react_loop/example_32.py
python3 module_06_functions_and_tools/lessons/lesson_32_json_and_the_react_loop/exercise_32.py
python3 module_06_functions_and_tools/lessons/lesson_32_json_and_the_react_loop/solution_32.py
```

### Module Project — Tool-Dispatching ReAct Support Agent
```bash
python3 module_06_functions_and_tools/project_react_tool_agent/react_agent.py
python3 module_06_functions_and_tools/project_react_tool_agent/check_project.py
```
