# Module 04 — Loops & Agent Step Guards

Welcome to **Module 04**, the final module of Phase 1 (Absolute Beginner Python). So far, your scripts have printed output (Module 01), cleaned and formatted text (Module 02), and made single-pass decisions (Module 03). Now you will teach your Python scripts — and your AI agent workflows — how to **repeat work safely and stop at the right time**.

---

## Learning Goals

By the end of this module, you will be able to:

1. Repeat a known number of actions with `for` loops, `range()`, and string iteration.
2. Control loops with `while`, counter updates (`+=`, `-=`), and hard `max_steps` / budget guards.
3. Exit early with `break`, skip noisy inputs safely with `continue` (always updating the counter first!), and escalate with loop `else:`.
4. Track progress across nested loops using accumulators, multi-line trace strings, and status flags.
5. Build interactive `while True:` CLI sessions with `'q'`/`'quit'` exits and `.isdigit()` input validation.

---

## Prerequisites

- **Modules 01–03** completed (`print()`, variables, data types, arithmetic, `input()`, strings, f-strings, slicing, comparisons, `if`/`elif`/`else`, boolean logic, and safety gates).
- **Zero-Forward-Reference Rule:** Every `example_XX.py`, `solution_XX.py`, and `bounded_triage.py` in this module uses **only** concepts from Modules 01–04 — no `def`, no lists/tuples/dicts/sets, no `try`/`except`, no `import`, no type hints, and no `if __name__ == "__main__":`.

---

## Lessons

| Lesson | Folder | Core Python Concepts | Agentic AI Tie-In |
| :---: | :--- | :--- | :--- |
| **16** | [`lessons/lesson_16_for_loops_and_range`](lessons/lesson_16_for_loops_and_range/notes_16.md) | `for`, `range(stop)`, `range(start, stop, step)`, string iteration | Numbering reasoning steps (`Step 1/4`, ...) & scanning prompt characters |
| **17** | [`lessons/lesson_17_while_loops_and_counters`](lessons/lesson_17_while_loops_and_counters/notes_17.md) | `while`, `+=`, `-=`, loop condition updates, preventing infinite loops | Hard `max_steps` and API budget ceiling |
| **18** | [`lessons/lesson_18_break_continue_and_loop_else`](lessons/lesson_18_break_continue_and_loop_else/notes_18.md) | `break`, `continue`, `while ... else` / `for ... else` | Stopping on resolution, skipping noisy turns, escalating on exhaustion |
| **19** | [`lessons/lesson_19_nested_loops_and_accumulators`](lessons/lesson_19_nested_loops_and_accumulators/notes_19.md) | Accumulators, multi-line trace strings, status flags, nested loops | Scanning retries across multiple services & building a trace report |
| **20** | [`lessons/lesson_20_interactive_cli_loops`](lessons/lesson_20_interactive_cli_loops/notes_20.md) | `while True:`, `'q'`/`'quit'` exit, blank & `.isdigit()` validation | Multi-turn interactive triage agent shell |

---

## Module Project

- **[`project_bounded_triage_loop/`](project_bounded_triage_loop/README.md)** — *Interactive Bounded Triage Loop*
  - Accepts multiple support tickets in an interactive session (`'q'`/`'quit'` to exit).
  - Validates non-blank tickets and numeric `max_steps` (`1`–`5`) safely with `.isdigit()`.
  - Classifies each ticket, runs a bounded retry loop, builds a readable step trace string, and escalates unresolved tickets when `max_steps` is exhausted.

---

## Run Commands

Run these from the repository root (`learn-python-with-agentic-ai-`):

### Lesson 16 — `for` Loops & `range()`
```bash
python3 module_04_loops_and_step_guards/lessons/lesson_16_for_loops_and_range/example_16.py
python3 module_04_loops_and_step_guards/lessons/lesson_16_for_loops_and_range/exercise_16.py
python3 module_04_loops_and_step_guards/lessons/lesson_16_for_loops_and_range/solution_16.py
```

### Lesson 17 — `while` Loops & Counters
```bash
python3 module_04_loops_and_step_guards/lessons/lesson_17_while_loops_and_counters/example_17.py
python3 module_04_loops_and_step_guards/lessons/lesson_17_while_loops_and_counters/exercise_17.py
python3 module_04_loops_and_step_guards/lessons/lesson_17_while_loops_and_counters/solution_17.py
```

### Lesson 18 — `break`, `continue` & Loop `else`
```bash
python3 module_04_loops_and_step_guards/lessons/lesson_18_break_continue_and_loop_else/example_18.py
python3 module_04_loops_and_step_guards/lessons/lesson_18_break_continue_and_loop_else/exercise_18.py
python3 module_04_loops_and_step_guards/lessons/lesson_18_break_continue_and_loop_else/solution_18.py
```

### Lesson 19 — Nested Loops & Accumulators
```bash
python3 module_04_loops_and_step_guards/lessons/lesson_19_nested_loops_and_accumulators/example_19.py
python3 module_04_loops_and_step_guards/lessons/lesson_19_nested_loops_and_accumulators/exercise_19.py
python3 module_04_loops_and_step_guards/lessons/lesson_19_nested_loops_and_accumulators/solution_19.py
```

### Lesson 20 — Interactive CLI Loops
```bash
python3 module_04_loops_and_step_guards/lessons/lesson_20_interactive_cli_loops/example_20.py
python3 module_04_loops_and_step_guards/lessons/lesson_20_interactive_cli_loops/exercise_20.py
python3 module_04_loops_and_step_guards/lessons/lesson_20_interactive_cli_loops/solution_20.py
```

### Module Project — Interactive Bounded Triage Loop
```bash
python3 module_04_loops_and_step_guards/project_bounded_triage_loop/bounded_triage.py
python3 module_04_loops_and_step_guards/project_bounded_triage_loop/check_project.py
```
