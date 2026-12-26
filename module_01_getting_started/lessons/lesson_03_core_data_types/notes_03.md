# Lesson 03: Core Data Types

- **Lesson Goal:** Recognize Python's **five core data types** (`str`, `int`, `float`, `bool`, `None`) and inspect any value's type using `type()`.
- **Estimated Time:** 25 minutes
- **Prerequisites:** Lesson 01 (`print()`), Lesson 02 (variables and `=`)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Snippet |
| :--- | :--- | :--- | :--- |
| **Data type** | The category of a value — tells Python what you are allowed to do with it. | Shapes of items (liquid, solid, label). | `type(42)` |
| **`str` (string)** | Text wrapped in quotes (`"..."` or `'...'`). | Words printed on a sticky note. | `name = "PolicyCopilot"` |
| **`int` (integer)** | Whole numbers with **no** decimal point (positive, zero, or negative). | Counting whole apples in a basket. | `max_steps = 8` |
| **`float`** | Numbers **with** a decimal point ("floating-point"). | Measuring weight like `0.2` kg. | `temperature = 0.2` |
| **`bool` (boolean)** | A yes/no truth value: **only** `True` or `False` (capitalized!). | A physical light switch (on/off). | `strict_mode = True` |
| **`None` (`NoneType`)** | A special value meaning "nothing here yet" or "no value." | An intentionally empty form field. | `last_error = None` |
| **`type()`** | A built-in command that reports the exact data type of any value. | A scanner that prints the label on a box. | `print(type(0.2))` |
| **`temperature`** | An AI setting (usually `0.0` to `1.0`) controlling how creative or predictable replies are. | A thermostat dial from "focused" to "creative." | `temperature = 0.2` |
| **`strict_mode`** | A `True`/`False` flag turning strict safety guardrails on or off. | A child-safety lock switch. | `strict_mode = True` |
| **`last_error`** | Tracks the most recent error message — starts as `None` when nothing has failed yet. | A blank incident report before any issue occurs. | `last_error = None` |

---

## Part 1: Core Python — Step by Step

### Step 1: The five core types side by side

```python
title = "SupportBot"    # str: text in quotes
steps = 5               # int: whole number
temp = 0.2              # float: decimal number
is_online = True        # bool: True or False
error = None            # NoneType: nothing yet
print(title, steps, temp, is_online, error)
```

**Exact output:**
```text
SupportBot 5 0.2 True None
```

**What happened:**
- Every single value in Python has a type, even though you don't write the type name out loud.
- Quotes (`"..."`) always make a `str`.
- A decimal point (`.`) always makes a `float` (even `2.0` is a `float`, not an `int`!).
- `True`, `False`, and `None` are **case-sensitive** and have **no quotes**.

### Step 2: Inspecting types with `type()`

Wrap any value or variable inside `type(...)` and print it:

```python
print(type("SupportBot"))
print(type(5))
print(type(0.2))
print(type(True))
print(type(None))
```

**Exact output:**
```text
<class 'str'>
<class 'int'>
<class 'float'>
<class 'bool'>
<class 'NoneType'>
```

**What happened:**
- Read `<class 'int'>` simply as "this value's type is `int`."
- Notice `None` reports `<class 'NoneType'>` — there is only one value of that type: `None`.

### Step 3: Look-alikes that are NOT the same type!

One of the biggest beginner surprises is that values that **print identically** can have completely **different types**:

```python
number_version = 3
text_version = "3"
print("Value 1:", number_version, type(number_version))
print("Value 2:", text_version, type(text_version))
```

**Exact output:**
```text
Value 1: 3 <class 'int'>
Value 2: 3 <class 'str'>
```

**What happened:**
- Both print as `3`, so your eyes cannot tell the difference in the output!
- Only `type()` reveals that `3` is an `int` (you can do math with it) while `"3"` is a `str` (it is just the character `3`).
- The same trap exists for `True` (`bool`) vs `"True"` (`str`), and `None` (`NoneType`) vs `"None"` (`str`).

### Step 4: Variables can change type when reassigned

Because variables are just labels pointing to values, a label can point to `None` at first and later point to a `str`:

```python
last_error = None
print("Start:", last_error, type(last_error))
last_error = "Timeout"
print("Later:", last_error, type(last_error))
```

**Exact output:**
```text
Start: None <class 'NoneType'>
Later: Timeout <class 'str'>
```

**What happened:**
- This pattern is everywhere in real Python: start empty (`None`), and replace with real text (`"Timeout"`) only if something goes wrong.

---

## Part 2: Agentic AI Connection

Look at a typical AI agent's configuration card — it uses **all five core types at once**:

- `agent_name = "PolicyCopilot"` (`str`) — human-friendly name shown in logs.
- `max_steps = 8` (`int`) — you can take 8 whole steps, never `8.5` steps!
- `temperature = 0.2` (`float`) — a dial between `0.0` (consistent, factual) and `1.0` (more varied).
- `strict_mode = True` (`bool`) — a clear on/off safety switch.
- `last_error = None` (`NoneType`) — clearly means "no error occurred yet" (much clearer than guessing between `""` or `"none"`!).

Mixing these up causes real bugs — for example, accidentally passing `"8"` instead of `8` or `"False"` instead of `False` breaks step limits and safety switches.

---

## Part 3: Line-by-Line Walkthrough of `example_03.py`

Open [`example_03.py`](example_03.py) and follow each step.

- **Lines 4–9 (Define config with all 5 types):**
  - `agent_name = "PolicyCopilot"` → `str`
  - `max_steps = 8` → `int`
  - `temperature = 0.2` → `float`
  - `strict_mode = True` → `bool`
  - `last_error = None` → `NoneType`
- **Lines 11–17 (Print value + type):** Calls `type(...)` on each setting so we see both its value and its exact Python type side by side.
- **Lines 19–24 (Compare `3` vs `"3"`):** Sets `retries_number = 3` and `retries_text = "3"`, then prints both. Notice the printed value looks identical (`3`), yet `type()` proves one is `int` and the other is `str`.
- **Lines 26–30 (Update `last_error`):**
  - Line 28 prints `None | type: <class 'NoneType'>`.
  - Line 29 reassigns `last_error` to `"Connection timed out"`.
  - Line 30 prints `Connection timed out | type: <class 'str'>`.

**Exact full output of `example_03.py`:**
```text
=== AGENT SETTINGS & DATA TYPES ===
agent_name: PolicyCopilot | type: <class 'str'>
max_steps: 8 | type: <class 'int'>
temperature: 0.2 | type: <class 'float'>
strict_mode: True | type: <class 'bool'>
last_error: None | type: <class 'NoneType'>

retries_number: 3 | type: <class 'int'>
retries_text: 3 | type: <class 'str'>

Before failure, last_error is: None | type: <class 'NoneType'>
After failure, last_error is: Connection timed out | type: <class 'str'>
```

---

## Part 4: Common Errors & How to Fix Them

### 1. Lowercase `true` / `false`
```python
strict_mode = true
```
**Verbatim Python error:**
```text
NameError: name 'true' is not defined
```
- **Why it happened:** Python booleans must start with a capital letter (`True` and `False`).
- **Fix:** Capitalize it: `strict_mode = True`.

### 2. Lowercase `none`
```python
last_error = none
```
**Verbatim Python error:**
```text
NameError: name 'none' is not defined
```
- **Why it happened:** Just like `True` and `False`, `None` is capitalized.
- **Fix:** Capitalize it: `last_error = None`.

### 3. Forgetting quotes around text
```python
agent = TriageBot
```
**Verbatim Python error:**
```text
NameError: name 'TriageBot' is not defined
```
- **Why it happened:** Without quotes, Python thinks `TriageBot` is the name of a variable you forgot to create.
- **Fix:** Wrap text in quotes: `agent = "TriageBot"`.

### 4. Trying to glue a `str` and an `int` with `+`
```python
print("Retries: " + 3)
```
**Verbatim Python error:**
```text
TypeError: can only concatenate str (not "int") to str
```
- **Why it happened:** You cannot mix `str` and `int` with `+`.
- **Fix:** Use a comma in `print()` instead: `print("Retries:", 3)` (in Lesson 05 you will also learn `str(3)`).

### 5. Passing multiple items to `type()`
```python
print(type(1, 2))
```
**Verbatim Python error:**
```text
TypeError: type() takes 1 or 3 arguments
```
- **Fix:** Check one value at a time: `print(type(1), type(2))`.

---

## Part 5: Quick Check Quiz

1. What is the type of `0.0`?
2. What is the type of `"True"`?
3. How do you check the exact data type of a variable named `last_error`?
4. Why is `last_error = None` better than `last_error = "none"` when no error has occurred?
5. What error happens if you write `flag = false`?

<details>
<summary><strong>Click to reveal answers</strong></summary>

1. `float` (because it has a decimal point!).
2. `str` (because it is wrapped in quotes!).
3. `type(last_error)`.
4. `None` explicitly represents "no value / missing" (`NoneType`), whereas `"none"` is just a 4-letter text word that looks like an actual error message.
5. `NameError: name 'false' is not defined` — booleans must be capitalized (`False`).

</details>

### Mini Extension Challenge

Add two more settings to a copy of `solution_03.py`:
- `cost_limit = 1.50` (`float`)
- `model_version = 2` (`int`)
Print each value and its `type()`. Then test what `type(2.0)` prints vs `type(2)`!

---

## Run Commands

Run these from the repository root (`learn-python-with-agentic-ai-/`):

```bash
python3 module_01_getting_started/lessons/lesson_03_core_data_types/example_03.py
python3 module_01_getting_started/lessons/lesson_03_core_data_types/exercise_03.py
python3 module_01_getting_started/lessons/lesson_03_core_data_types/solution_03.py
```
