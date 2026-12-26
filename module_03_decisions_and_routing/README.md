# Module 03: Decisions & Routing

**Phase 1 — Absolute Beginner Python · Lessons 11–15 · Small Project**

In Modules 01 and 02, your Python scripts ran in a straight line from top to bottom: they stored data, did math, and cleaned text. In **Module 03**, your code learns to **think and decide**. You will write deterministic checks, guard against missing or blank data, route support tickets to the right intent, combine conditions safely, and enforce a **safety-first autonomy ladder** before an AI agent ever takes action.

---

## Module Goals

By the end of Module 03, you will be able to:
- Compare numbers and text accurately using `==`, `!=`, `<`, `<=`, `>`, `>=`, `in`, and `not in` (with `.lower()` normalization).
- Distinguish **truthy** vs **falsy** values (especially `""` vs `"   "` and `0` vs `None`) and check `is None` / `is not None`.
- Control program flow with `if`, `elif`, `else`, colons `:`, and clean 4-space indentation.
- Combine multiple rules using `and`, `or`, and `not` while avoiding precedence, short-circuit, and `"a" or "b" in text` bugs.
- Design **safety-first decision gates** using nested `if` vs flat `elif`, conditional expressions (ternaries), and a 3-tier autonomy ladder (`execute` / `ask_clarification` / `escalate`).

---

## Prerequisites

- **Module 01:** `print()`, variables, core types (`str`, `int`, `float`, `bool`, `None`), arithmetic, `input()`, type casting.
- **Module 02:** Strings, escaping, concatenation, `len()`, string methods (`.strip()`, `.lower()`, `.upper()`, etc.), f-strings, indexing, and slicing.

> **Strict Zero-Forward-Reference Rule:** Every `example_NN.py`, `solution_NN.py`, and `ticket_router.py` in this module uses **only** concepts from Modules 01–03. There are zero `def` functions, zero `for`/`while` loops, zero lists/dicts/tuples/sets, zero `try`/`except`, zero `import` statements, zero type hints, and zero `if __name__ == "__main__":` guards in lesson examples, solutions, or the project app.

---

## Lessons

| Lesson | Topic | Agentic AI Connection | Files |
| :---: | :--- | :--- | :--- |
| **11** | Comparisons & Membership (`==`, `!=`, `<`, `<=`, `>`, `>=`, `in`, `not in`) | Spotting `"503"`, `"outage"`, and `"invoice"` in tickets | [notes](lessons/lesson_11_comparisons_and_membership/notes_11.md) · [example](lessons/lesson_11_comparisons_and_membership/example_11.py) · [exercise](lessons/lesson_11_comparisons_and_membership/exercise_11.py) · [solution](lessons/lesson_11_comparisons_and_membership/solution_11.py) |
| **12** | Truthiness & `None` Checks (`bool()`, truthy/falsy, `is None`, `is not None`) | Detecting blank tickets and missing errors (`last_error is None`) | [notes](lessons/lesson_12_truthiness_and_none_checks/notes_12.md) · [example](lessons/lesson_12_truthiness_and_none_checks/example_12.py) · [exercise](lessons/lesson_12_truthiness_and_none_checks/exercise_12.py) · [solution](lessons/lesson_12_truthiness_and_none_checks/solution_12.py) |
| **13** | `if`, `elif`, `else` & Indentation (`:`, 4 spaces, branch ordering) | Fast deterministic intent router (`outage`/`billing`/`general`) | [notes](lessons/lesson_13_if_elif_else_and_indentation/notes_13.md) · [example](lessons/lesson_13_if_elif_else_and_indentation/example_13.py) · [exercise](lessons/lesson_13_if_elif_else_and_indentation/exercise_13.py) · [solution](lessons/lesson_13_if_elif_else_and_indentation/solution_13.py) |
| **14** | Boolean Logic: `and`, `or`, `not` (precedence, short-circuit, `or` trap) | Combining tier, outage status, and approval flags safely | [notes](lessons/lesson_14_boolean_logic_and_or_not/notes_14.md) · [example](lessons/lesson_14_boolean_logic_and_or_not/example_14.py) · [exercise](lessons/lesson_14_boolean_logic_and_or_not/exercise_14.py) · [solution](lessons/lesson_14_boolean_logic_and_or_not/solution_14.py) |
| **15** | Safety Gates & Nested Decisions (nested `if` vs flat `elif`, ternary) | 3-tier autonomy ladder (`execute` / `ask_clarification` / `escalate`) | [notes](lessons/lesson_15_safety_gates_and_nested_decisions/notes_15.md) · [example](lessons/lesson_15_safety_gates_and_nested_decisions/example_15.py) · [exercise](lessons/lesson_15_safety_gates_and_nested_decisions/exercise_15.py) · [solution](lessons/lesson_15_safety_gates_and_nested_decisions/solution_15.py) |

---

## Module Project: Smart Support Ticket Router & Safety Gate

- Folder: [`project_ticket_router/`](project_ticket_router/README.md)
- App: [`ticket_router.py`](project_ticket_router/ticket_router.py) (~55 lines, Modules 01–03 only)
- Automated check script: [`check_project.py`](project_ticket_router/check_project.py)

Takes a support ticket, customer tier, estimated action cost, confidence score, optional last error, and human approval flag — cleans the inputs, detects the intent, checks safety gates first, and outputs a clear routing decision using the 3-tier autonomy ladder (`execute`, `ask_clarification`, or `escalate`).

---

## Run Commands

Run from the repository root:

```bash
# Lesson 11 — Comparisons & Membership
python3 module_03_decisions_and_routing/lessons/lesson_11_comparisons_and_membership/example_11.py
python3 module_03_decisions_and_routing/lessons/lesson_11_comparisons_and_membership/exercise_11.py
python3 module_03_decisions_and_routing/lessons/lesson_11_comparisons_and_membership/solution_11.py

# Lesson 12 — Truthiness & None Checks
python3 module_03_decisions_and_routing/lessons/lesson_12_truthiness_and_none_checks/example_12.py
python3 module_03_decisions_and_routing/lessons/lesson_12_truthiness_and_none_checks/exercise_12.py
python3 module_03_decisions_and_routing/lessons/lesson_12_truthiness_and_none_checks/solution_12.py

# Lesson 13 — if, elif, else & Indentation
python3 module_03_decisions_and_routing/lessons/lesson_13_if_elif_else_and_indentation/example_13.py
python3 module_03_decisions_and_routing/lessons/lesson_13_if_elif_else_and_indentation/exercise_13.py
python3 module_03_decisions_and_routing/lessons/lesson_13_if_elif_else_and_indentation/solution_13.py

# Lesson 14 — Boolean Logic: and, or, not
python3 module_03_decisions_and_routing/lessons/lesson_14_boolean_logic_and_or_not/example_14.py
python3 module_03_decisions_and_routing/lessons/lesson_14_boolean_logic_and_or_not/exercise_14.py
python3 module_03_decisions_and_routing/lessons/lesson_14_boolean_logic_and_or_not/solution_14.py

# Lesson 15 — Safety Gates & Nested Decisions
python3 module_03_decisions_and_routing/lessons/lesson_15_safety_gates_and_nested_decisions/example_15.py
python3 module_03_decisions_and_routing/lessons/lesson_15_safety_gates_and_nested_decisions/exercise_15.py
python3 module_03_decisions_and_routing/lessons/lesson_15_safety_gates_and_nested_decisions/solution_15.py

# Module Project — Smart Support Ticket Router & Safety Gate
python3 module_03_decisions_and_routing/project_ticket_router/ticket_router.py
python3 module_03_decisions_and_routing/project_ticket_router/check_project.py
```
