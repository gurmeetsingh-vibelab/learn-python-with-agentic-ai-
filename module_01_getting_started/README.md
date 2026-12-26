# Module 01: Getting Started

Welcome to the very first module of **Learn Python with Agentic AI**. No prior coding experience is required—we start from a completely blank screen and build up to a working, interactive **Agent Startup & Token Cost Calculator**.

Every lesson in this module follows a **strict zero-forward-reference rule**:
- Scripts run cleanly from **top to bottom**.
- No functions (`def`), no conditions (`if`/`elif`/`else`), no loops, no lists/dictionaries, no imports, no f-strings, and no type hints yet!
- Every new symbol, Python keyword, and AI term is explained in plain English before you use it.

---

## Module Goals

By the end of Module 01, you will be able to:
1. Run Python `.py` files from the terminal and read how Python executes lines top to bottom.
2. Print clear startup banners, log lines, and labeled values using `print()` and document code with `#` comments.
3. Store, name (`snake_case`), update, and label constant values (`ALL_CAPS`) using variables and `=`.
4. Identify and inspect the five core Python data types: `str`, `int`, `float`, `bool`, and `None`.
5. Perform safe arithmetic (`+`, `-`, `*`, `/`, `//`, `%`, `**`), follow operator precedence, and round results with `round()`.
6. Read text from a user with `input()` and convert between types with `int()`, `float()`, `str()`, and `bool()`.

## Prerequisites

- **Zero coding experience.**
- Python **3.11 or newer** installed (`python3 --version` to verify).
- A terminal (Command Prompt / PowerShell / Terminal / VS Code terminal).

---

## Lessons

| Lesson | Topic | Agentic AI Tie-In | Notes | Code |
| :--- | :--- | :--- | :--- | :--- |
| **01** | Your First Python Program | Agent startup banner & log lines | [`notes_01.md`](lessons/lesson_01_your_first_program/notes_01.md) | [`example_01.py`](lessons/lesson_01_your_first_program/example_01.py) · [`exercise_01.py`](lessons/lesson_01_your_first_program/exercise_01.py) · [`solution_01.py`](lessons/lesson_01_your_first_program/solution_01.py) |
| **02** | Variables & Assignment | Agent name, model name, step counter | [`notes_02.md`](lessons/lesson_02_variables_and_assignment/notes_02.md) | [`example_02.py`](lessons/lesson_02_variables_and_assignment/example_02.py) · [`exercise_02.py`](lessons/lesson_02_variables_and_assignment/exercise_02.py) · [`solution_02.py`](lessons/lesson_02_variables_and_assignment/solution_02.py) |
| **03** | Core Data Types | `temperature`, `max_steps`, `strict_mode`, `last_error` | [`notes_03.md`](lessons/lesson_03_core_data_types/notes_03.md) | [`example_03.py`](lessons/lesson_03_core_data_types/example_03.py) · [`exercise_03.py`](lessons/lesson_03_core_data_types/exercise_03.py) · [`solution_03.py`](lessons/lesson_03_core_data_types/solution_03.py) |
| **04** | Numbers & Arithmetic | Token estimate (`chars // 4`) & API cost math | [`notes_04.md`](lessons/lesson_04_numbers_and_arithmetic/notes_04.md) | [`example_04.py`](lessons/lesson_04_numbers_and_arithmetic/example_04.py) · [`exercise_04.py`](lessons/lesson_04_numbers_and_arithmetic/exercise_04.py) · [`solution_04.py`](lessons/lesson_04_numbers_and_arithmetic/solution_04.py) |
| **05** | User Input & Type Casting | Interactive token & API cost calculator | [`notes_05.md`](lessons/lesson_05_user_input_and_type_casting/notes_05.md) | [`example_05.py`](lessons/lesson_05_user_input_and_type_casting/example_05.py) · [`exercise_05.py`](lessons/lesson_05_user_input_and_type_casting/exercise_05.py) · [`solution_05.py`](lessons/lesson_05_user_input_and_type_casting/solution_05.py) |

## Mini-Project

- **[`project_agent_cost_calculator/`](project_agent_cost_calculator/README.md)** — **Agent Startup & Token Cost Calculator** (Tiny, ~30 lines)
  - Brings together every skill from Lessons 01–05: prints a startup banner, stores pricing constants, asks the user for agent name, prompt character count, and expected reply character count, converts the inputs, estimates tokens, calculates total API cost, and prints a clean summary receipt.

---

## Run Commands

Run these from the repository root (`learn-python-with-agentic-ai-/`):

### Lesson 01 — Your First Python Program
```bash
python3 module_01_getting_started/lessons/lesson_01_your_first_program/example_01.py
python3 module_01_getting_started/lessons/lesson_01_your_first_program/exercise_01.py
python3 module_01_getting_started/lessons/lesson_01_your_first_program/solution_01.py
```

### Lesson 02 — Variables & Assignment
```bash
python3 module_01_getting_started/lessons/lesson_02_variables_and_assignment/example_02.py
python3 module_01_getting_started/lessons/lesson_02_variables_and_assignment/exercise_02.py
python3 module_01_getting_started/lessons/lesson_02_variables_and_assignment/solution_02.py
```

### Lesson 03 — Core Data Types
```bash
python3 module_01_getting_started/lessons/lesson_03_core_data_types/example_03.py
python3 module_01_getting_started/lessons/lesson_03_core_data_types/exercise_03.py
python3 module_01_getting_started/lessons/lesson_03_core_data_types/solution_03.py
```

### Lesson 04 — Numbers & Arithmetic
```bash
python3 module_01_getting_started/lessons/lesson_04_numbers_and_arithmetic/example_04.py
python3 module_01_getting_started/lessons/lesson_04_numbers_and_arithmetic/exercise_04.py
python3 module_01_getting_started/lessons/lesson_04_numbers_and_arithmetic/solution_04.py
```

### Lesson 05 — User Input & Type Casting
```bash
python3 module_01_getting_started/lessons/lesson_05_user_input_and_type_casting/example_05.py
python3 module_01_getting_started/lessons/lesson_05_user_input_and_type_casting/exercise_05.py
python3 module_01_getting_started/lessons/lesson_05_user_input_and_type_casting/solution_05.py
```

### Mini-Project — Agent Startup & Token Cost Calculator
```bash
python3 module_01_getting_started/project_agent_cost_calculator/cost_calculator.py
python3 module_01_getting_started/project_agent_cost_calculator/check_project.py
```
