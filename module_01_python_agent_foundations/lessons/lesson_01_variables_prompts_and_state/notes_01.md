# Lesson 01: Variables, Types, F-Strings & Prompt Templates

---

## Glossary: Key Terms Used in This Lesson

| Term | Plain-English Meaning |
| :--- | :--- |
| **Variable** | A named label attached to a value in memory so you can reuse or update it (`agent_name = "Bot"`). |
| **Data Type** | The kind of value stored (`str` text, `int` whole number, `float` decimal, `bool` True/False). |
| **Immutable** | Cannot be altered in place (`str` is immutable—`.strip()` returns a *new* string instead of changing the original). |
| **Method** | A built-in action attached to a value with a dot, like `" hi ".strip()` or `text.split()`. |
| **Escape Character (`\n`)** | A special backslash code inside strings—`\n` represents a **newline** (pressing Enter). |
| **F-String** | A string starting with `f"..."` that lets you insert variables and expressions directly inside `{ }`. |
| **Function (`def`)** | A named reusable block of code (`def main() -> None:`). Covered deeply in Lesson 03. |
| **Comment (`#`) / Docstring (`"""`)** | Notes ignored by Python (`#`) or documentation strings (`"""..."""`) explaining what code does. |
| **LLM** | Large Language Model—an AI engine (like Gemini, GPT, or Claude) that predicts text/JSON from a prompt. |
| **Prompt** | The text instructions and user input sent to an LLM. |
| **System Prompt vs. User Prompt** | `system_prompt` sets permanent rules/role; `user_prompt` carries the current user's question or ticket. |
| **Temperature** | A number (`0.0`–`1.0+`) controlling randomness: `0.1` = focused/consistent; `0.9` = creative/varied. |
| **Token** | A piece of a word (~4 English characters on average) used by LLMs to measure length limits and API cost. |

---

## Part 1: Core Python — Every Concept & Syntax Used in Lesson 01

### 1.1 How Python Reads Files, Comments & Functions
When you run `python example_01.py`, Python reads from **top to bottom**:
- Lines starting with **`#`** are **comments**—Python skips them; they exist for humans.
- Triple-quoted blocks **`"""..."""`** at the top of a file or function are **docstrings** explaining purpose.
- **`def main() -> None:`** groups our example steps into a function named `main` (`-> None` means it prints output and returns nothing).
- **`if __name__ == "__main__":`** at the very bottom tells Python: *"Run `main()` only when someone executes this file directly, NOT if another file imports it."*

### 1.2 Variables & Assignment (`=`)
In Python, **`=` means assignment (store)**, NOT mathematical equality (`==` checks equality!):
```python
agent_name = "TriageBot"
max_steps = 4
max_steps = max_steps + 1   # Evaluates right side (4 + 1 = 5), then updates `max_steps` to 5
print(max_steps)            # Output: 5
```

**Naming Rules (`snake_case`):**
- Use letters, digits, and `_`. Cannot start with a digit (`1step` fails) and cannot contain spaces (`max steps` fails).
- Case-sensitive (`max_steps` != `Max_Steps`).
- Standard style: lowercase words with underscores (`raw_user_ticket`, `clean_ticket`).

### 1.3 The 4 Core Primitive Types & `type(x).__name__`
Every value in Python has a type. Calling `type(value)` inspects it, and `.__name__` extracts its short name as text:

```python
clean_name = "Asha"    # str   -> text inside quotes
lessons_done = 1       # int   -> whole number (no decimal point)
hours_studied = 1.5    # float -> decimal number
is_ready = True        # bool  -> only True or False (capital T / F!)

print(type(clean_name))           # <class 'str'>
print(type(clean_name).__name__)  # str
```

**Type Conversion (Casting):**
Convert text numbers before doing math:
```python
steps = int("5")        # "5" -> 5
temp = float("0.1")     # "0.1" -> 0.1
code = str(503)         # 503 -> "503"
```

### 1.4 Strings, Quotes (`'...'` vs `"..."`), `\n` & Parenthesized Joining
Notice two handy Python string tricks used in `example_01.py`:

1. **Mixing single and double quotes cleanly:**
   If your text contains double quotes (like JSON `"intent"`), wrap the outer string in **single quotes `'...'`** so Python doesn't get confused where the string ends:
   ```python
   json_hint = 'Respond in JSON like: {"intent": "<category>"}'
   ```
2. **Joining multi-line strings inside `( ... )`:**
   Inside parentheses `( )`, placing string literals on consecutive lines **without commas** automatically glues them into one string:
   ```python
   system_prompt = (
       "Line 1\n"
       "Line 2"
   )
   # Result: "Line 1\nLine 2"  (Two lines because of \n!)
   ```
   *(Be careful: adding a comma at the end of a line inside `(...)` turns it into a `tuple`, not a `str`!)*
3. **String repetition (`*`):**
   Used in `exercise_01.py`: `"a" * 40` repeats `"a"` 40 times (`"aaaa...a"`).

### 1.5 Essential String Methods & Built-in Functions (`strip`, `split`, `len`, `max`)
- **`.strip()`**: Removes spaces, tabs, and `\n` newlines from the **start and end** of a string. Remember: strings are **immutable**, so save the returned value (`clean = raw.strip()`).
- **`.lower()` / `.upper()`**: Converts text to lowercase or uppercase.
- **`.split()`**: Splits a sentence on spaces/newlines into a list of words (`"a b c".split()` -> `["a", "b", "c"]`).
- **`len(x)`**: Counts characters in a `str` (`len("hi")` -> `2`) OR words in a `list` (`len("hi there".split())` -> `2`).
- **`max(a, b)`**: Returns the bigger value (`max(1, 0)` -> `1`).

### 1.6 Arithmetic (`/` vs `//`) & Operator Precedence
```python
print(10 / 4)    # 2.5  (normal division -> always gives float)
print(10 // 4)   # 2    (integer floor division -> drops remainder)
print((67 / 1000) * 0.0005)  # Parentheses control order of operations clearly
```

### 1.7 F-Strings & Number Formatting (`:.1f`, `:.6f`)
Putting **`f`** before the opening quote lets you embed variables and format numbers right inside `{ }`:
```python
temperature = 0.1
cost = 0.0000335

print(f"temp={temperature:.1f}")    # temp=0.1       (1 decimal place)
print(f"cost=${cost:.6f}")          # cost=$0.000034 (6 decimal places, rounded)
```
Let's decode `:.6f`:
- `:` starts the format rule.
- `.6` means 6 digits after the decimal point.
- `f` means fixed-point decimal number.

**Escaping literal `{ }` inside an f-string:**
Inside an f-string, Python expects `{...}` to be a variable! If you need literal curly braces inside an f-string (for JSON), double them as `{{` and `}}`. Inside a normal string (without `f`), single `{` and `}` stay literal.

---

## Part 2: Agentic AI Concepts Explained Simply

### 2.1 What Makes Something an "Agent" Instead of Just a Chatbot?
- A **plain chatbot** takes one prompt and replies once.
- An **AI agent** follows a goal across **multiple steps** (`max_steps`), decides which tools/actions to take, formats structured outputs (like JSON), and tracks token/cost limits so it stays safe and on-budget.

### 2.2 Anatomy of an Agent Prompt (`system_prompt` + `user_prompt`)
Every production prompt separates **instructions** from **user data**:
1. **`system_prompt`**: Defines who the agent is (`SupportTriageBot`), its operating constraints (`temperature=0.1, max_steps=4, strict_mode=True`), and the exact output format (`{"intent": ..., "confidence": ...}`).
2. **`user_prompt`**: Injects the cleaned live input (`clean_ticket`).

### 2.3 Why `temperature`, `max_steps`, and Token Estimation Matter
- **`temperature = 0.1`:** Agents must emit valid JSON and pick the right tool reliably—high randomness (`0.9`) breaks structured outputs.
- **`max_steps = 4`:** Hard safety limit preventing runaway loops.
- **Tokens & Cost Telemetry:** LLM APIs limit total prompt+reply tokens and bill per 1,000 (or 1,000,000) tokens. Estimating `max(1, len(text) // 4)` lets you track and budget prompt size before calling a paid API!

---

## Part 3: Line-by-Line Walkthrough of `example_01.py`

Open [example_01.py](example_01.py) and trace its execution:
1. **Part A (Lines 12–24):**
   - Assigns `learner_name = "  Asha  "` (`str`), `lessons_done = 1` (`int`), `hours_studied = 1.5` (`float`), `is_ready = True` (`bool`).
   - `clean_name = learner_name.strip()` removes the extra spaces -> `"Asha"`.
   - Prints values and their runtime type names via `type(...).__name__`.
2. **Part B (Lines 30–60):**
   - Sets agent config variables (`agent_name`, `model_name`, `temperature`, `max_steps`, `strict_mode`).
   - Cleans `raw_user_ticket` (`"   My invoice...\n"`) using `.strip()`.
   - Builds `system_prompt` using parenthesized string concatenation—lines 1–2 are f-strings ending with `\n`, while line 3 is a plain single-quoted string so `{"intent": ...}` needs no `{{ }}` escaping!
   - Joins `system_prompt` and `user_prompt` with `\n\n` (a blank line between them).
   - Computes `word_count = len(full_prompt.split())`, `estimated_tokens = max(1, len(full_prompt) // 4)`, and `estimated_cost_usd = (estimated_tokens / 1000) * 0.0005`.

---

## Part 4: Step-by-Step Guide for `exercise_01.py`

Open [exercise_01.py](exercise_01.py). Look at the signature of both tasks:

### Task 1: `build_agent_prompt(agent_role: str, user_query: str, max_steps: int, allow_tools: bool) -> str`
- **What `-> str` means:** The function must `return` a string.
- **Steps:**
  1. Clean both text inputs: `clean_role = agent_role.strip()` and `clean_query = user_query.strip()`.
  2. Return a 4-line f-string matching the exact labels:
     ```python
     return (
         f"Role: {clean_role}\n"
         f"ToolsEnabled: {allow_tools}\n"
         f"MaxSteps: {max_steps}\n"
         f"Query: {clean_query}"
     )
     ```
  *(Notice there is NO trailing `\n` after `Query: {clean_query}`!)*

### Task 2: `estimate_prompt_tokens(prompt_text: str) -> int`
- **Steps:**
  1. Check if `prompt_text` is empty or only spaces: `if not prompt_text.strip(): return 0`.
  2. Otherwise return `max(1, len(prompt_text) // 4)`.
- **How `run_checks()` tests your code:**
  - `assert condition, message` verifies each test case (`"" -> 0`, `"   " -> 0`, `"hi" -> 1`, `"a" * 40 -> 10`). If any fails, Python prints the `AssertionError`.

Run both files:
```bash
python module_01_python_agent_foundations/lessons/lesson_01_variables_prompts_and_state/example_01.py
python module_01_python_agent_foundations/lessons/lesson_01_variables_prompts_and_state/exercise_01.py
```

---

## Common Pitfalls

1. **Forgetting the `f` prefix:** `"{agent_name}"` prints literal `{agent_name}` instead of its value.
2. **Adding commas inside parenthesized multi-line strings:** `("a\n", "b")` creates a 2-item `tuple`, NOT a single string! Omit commas to concatenate lines into one `str`.
3. **Calling `.strip()` without reassigning:** `ticket.strip()` alone does not modify `ticket`.
4. **Mixing `str` and `int`:** `"4" + 1` raises `TypeError`; convert with `int("4")` first.

### Quick Check Questions
1. What is printed by `x = "  Hi  "; x.strip(); print(repr(x))`? *(Answer: `'  Hi  '` — strings are immutable until saved back!)*
2. Why does line 44 of `example_01.py` wrap the JSON text in `'...'` without an `f` prefix? *(Answer: Single quotes let double quotes `"intent"` appear cleanly inside, and omitting `f` lets `{ }` stay literal JSON without `{{ }}`.)*
3. What is the difference between `9 / 4` and `9 // 4`? *(Answer: `2.25` vs `2`.)*
4. What does `max(1, len("hi") // 4)` evaluate to, and why do we use `max(1, ...)`? *(Answer: `1`, because `2 // 4 == 0`, and non-empty prompts still cost at least 1 token.)*
5. What does `if __name__ == "__main__":` do? *(Answer: Runs `main()` / `run_checks()` only when the file is executed directly, not when imported.)*
