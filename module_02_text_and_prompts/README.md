# Module 02: Text & Prompts (`module_02_text_and_prompts`)

**Phase 1 — Absolute Beginner Python**

In this module you will master working with **text (strings)** in Python — from writing safe quotes and JSON-ready system prompts, to cleaning messy customer emails, formatting dynamic telemetry with f-strings, and truncating oversized messages to a character budget.

- **Prerequisite:** Module 01 (`module_01_getting_started` — `print()`, variables, core types, arithmetic, `input()`, and type casting)
- **Zero-Forward-Reference Rule:** Every `example_XX.py`, `solution_XX.py`, and `project_prompt_builder/prompt_builder.py` runs strictly top-to-bottom using **only Modules 01–02 concepts** — zero `def`, `if`/`elif`/`else`, `for`/`while`, lists/dicts/tuples/sets, `try`/`except`, `import`, type hints, or `if __name__ == "__main__"`.

---

## Lessons (06–10)

| Lesson | Topic | Agentic AI Tie-In | Files |
| :---: | :--- | :--- | :--- |
| **06** | Strings, Quotes & Escape Characters | System vs. user prompts containing JSON double quotes | [notes](lessons/lesson_06_strings_quotes_and_escapes/notes_06.md) · [example](lessons/lesson_06_strings_quotes_and_escapes/example_06.py) · [exercise](lessons/lesson_06_strings_quotes_and_escapes/exercise_06.py) · [solution](lessons/lesson_06_strings_quotes_and_escapes/solution_06.py) |
| **07** | Joining & Repeating Strings | Assembling multi-part prompts & clean divider banners | [notes](lessons/lesson_07_joining_and_repeating_strings/notes_07.md) · [example](lessons/lesson_07_joining_and_repeating_strings/example_07.py) · [exercise](lessons/lesson_07_joining_and_repeating_strings/exercise_07.py) · [solution](lessons/lesson_07_joining_and_repeating_strings/solution_07.py) |
| **08** | String Methods & Immutability | Cleaning messy customer emails & support tickets | [notes](lessons/lesson_08_string_methods_and_immutability/notes_08.md) · [example](lessons/lesson_08_string_methods_and_immutability/example_08.py) · [exercise](lessons/lesson_08_string_methods_and_immutability/exercise_08.py) · [solution](lessons/lesson_08_string_methods_and_immutability/solution_08.py) |
| **09** | F-Strings & Formatting | Dynamic prompt templates & token/cost telemetry | [notes](lessons/lesson_09_f_strings_and_formatting/notes_09.md) · [example](lessons/lesson_09_f_strings_and_formatting/example_09.py) · [exercise](lessons/lesson_09_f_strings_and_formatting/exercise_09.py) · [solution](lessons/lesson_09_f_strings_and_formatting/solution_09.py) |
| **10** | String Indexing & Slicing | Truncating oversized user messages safely | [notes](lessons/lesson_10_string_indexing_and_slicing/notes_10.md) · [example](lessons/lesson_10_string_indexing_and_slicing/example_10.py) · [exercise](lessons/lesson_10_string_indexing_and_slicing/exercise_10.py) · [solution](lessons/lesson_10_string_indexing_and_slicing/solution_10.py) |

> **Note on auto-checks:** Each `exercise_XX.py` includes a clearly marked `# === AUTO-CHECK (Uses 'if' — taught in Module 03!) ===` section at the bottom that prints `[PASS]`, `[FAIL]`, or `[TODO]` for your answers.

---

## Mini-Project: Prompt Template Builder & Input Cleaner

Folder: [`project_prompt_builder/`](project_prompt_builder/README.md)

A ~40-line interactive script (`prompt_builder.py`) that brings all five lessons together:
- Reads agent name, customer email, ticket message, and character budget with `input()`.
- Cleans inputs using chained string methods without mutating the originals.
- Inspects raw input with `!r`, counts `"error"` mentions, and truncates safely using slicing (`[:max_chars]`).
- Assembles a JSON-instructed multi-part prompt with literal `{{ }}` braces, divider banners, and an aligned token/cost telemetry table.

---

## Exact Run Commands

```bash
# Lesson 06
python3 module_02_text_and_prompts/lessons/lesson_06_strings_quotes_and_escapes/example_06.py
python3 module_02_text_and_prompts/lessons/lesson_06_strings_quotes_and_escapes/exercise_06.py
python3 module_02_text_and_prompts/lessons/lesson_06_strings_quotes_and_escapes/solution_06.py

# Lesson 07
python3 module_02_text_and_prompts/lessons/lesson_07_joining_and_repeating_strings/example_07.py
python3 module_02_text_and_prompts/lessons/lesson_07_joining_and_repeating_strings/exercise_07.py
python3 module_02_text_and_prompts/lessons/lesson_07_joining_and_repeating_strings/solution_07.py

# Lesson 08
python3 module_02_text_and_prompts/lessons/lesson_08_string_methods_and_immutability/example_08.py
python3 module_02_text_and_prompts/lessons/lesson_08_string_methods_and_immutability/exercise_08.py
python3 module_02_text_and_prompts/lessons/lesson_08_string_methods_and_immutability/solution_08.py

# Lesson 09
python3 module_02_text_and_prompts/lessons/lesson_09_f_strings_and_formatting/example_09.py
python3 module_02_text_and_prompts/lessons/lesson_09_f_strings_and_formatting/exercise_09.py
python3 module_02_text_and_prompts/lessons/lesson_09_f_strings_and_formatting/solution_09.py

# Lesson 10
python3 module_02_text_and_prompts/lessons/lesson_10_string_indexing_and_slicing/example_10.py
python3 module_02_text_and_prompts/lessons/lesson_10_string_indexing_and_slicing/exercise_10.py
python3 module_02_text_and_prompts/lessons/lesson_10_string_indexing_and_slicing/solution_10.py

# Mini-Project & Automated Check
python3 module_02_text_and_prompts/project_prompt_builder/prompt_builder.py
python3 module_02_text_and_prompts/project_prompt_builder/check_project.py
```
