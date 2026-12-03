# Lesson 01: Variables, Types, F-Strings & Prompt Templates

---

## Part 1: Core Python — Variables, Primitive Types, Strings & F-Strings

### 1.1 How Python Executes Your Code & Stores Variables
When you run `python file.py`, Python reads your file from **top to bottom, one line at a time**.
Whenever you write `=`, Python evaluates the **right side first**, creates a value in memory, and attaches the **left-side name** (the variable) to it:

```python
agent_name = "TriageBot"
max_steps = 4
max_steps = max_steps + 1   # Right side: 4 + 1 = 5; rebinds `max_steps` to 5
print(max_steps)            # Output: 5
```

**Variable Naming Rules (`snake_case`):**
- Allowed: letters, digits, and underscores (`_`). Cannot start with a digit (`1st_step` is a `SyntaxError`).
- Case-sensitive: `step` and `Step` are two different variables.
- Convention: use lowercase words separated by underscores (`user_query`, `max_tokens`), and ALL_CAPS for constants that shouldn't change (`DEFAULT_TIMEOUT = 30`).

### 1.2 The 4 Core Primitive Data Types
Every piece of data in Python has a type. You can inspect any value's type with `type(value)`:

| Type | Name | Examples | Notes & Edge Cases |
| :--- | :--- | :--- | :--- |
| `str` | String (text) | `"hello"`, `'E402'`, `"""multi\nline"""` | Immutable text inside matching single, double, or triple quotes |
| `int` | Integer | `0`, `5`, `-12`, `10_000` | Whole numbers of unlimited size; underscores make large numbers readable |
| `float` | Floating-point | `0.1`, `3.14`, `-0.005` | Decimal numbers (note: `0.1 + 0.2 == 0.30000000000000004` due to binary float math) |
| `bool` | Boolean | `True`, `False` | Must start with capital `T` / `F`; used for conditions and flags |

**Type Conversion (Casting):**
Input coming from files, CLI, or web forms arrives as text (`str`). Convert explicitly before doing math:
```python
raw_steps = "5"
steps = int(raw_steps)          # "5" -> 5
temp = float("0.2")             # "0.2" -> 0.2
label = str(404)                # 404 -> "404"
has_text = bool("hello")        # True (non-empty strings are truthy; "" is False)
```

### 1.3 Arithmetic & Integer Division (`/` vs `//`)
```python
print(10 / 4)    # 2.5  (true float division)
print(10 // 4)   # 2    (floor integer division -> drops decimal)
print(10 % 4)    # 2    (modulo -> remainder)
print(2 ** 3)    # 8    (exponentiation)
```

### 1.4 Strings, Indexing, Slicing & Essential Methods
Strings are sequences of characters, indexed starting at **`0`**:
```python
code = "ERR-503"
print(code[0])      # 'E'   (first character)
print(code[-1])     # '3'   (last character)
print(code[0:3])    # 'ERR' (slice from index 0 up to—not including—3)
```

Everyday string methods you will use constantly in AI engineering:
```python
raw = "   Urgent: CHECKOUT Failed!  \n"
print(raw.strip())                       # "Urgent: CHECKOUT Failed!"
print(raw.strip().lower())               # "urgent: checkout failed!"
print(raw.strip().replace("!", "."))     # "Urgent: CHECKOUT Failed."
print(raw.strip().split())               # ['Urgent:', 'CHECKOUT', 'Failed!']
print(len("hello"))                      # 5 (character count)
```
> **Important:** Strings are **immutable**. Calling `raw.strip()` does **not** change `raw`; it returns a brand-new cleaned string. Save it back (`clean = raw.strip()`)!

### 1.5 F-Strings (Formatted String Literals)
Put `f` before your opening quote and wrap expressions inside `{ }`:
```python
user = "Asha"
tokens = 128
cost = 0.00019234

print(f"User={user}, Tokens={tokens}, Cost=${cost:.4f}")
# Output: User=Asha, Tokens=128, Cost=$0.0002
```
You can run expressions right inside `{ }`:
```python
name = "  triage_bot "
print(f"Agent: {name.strip().upper()}")   # Agent: TRIAGE_BOT
```

---

## Part 2: Why This Matters in Agentic AI

Every LLM call starts with **two ingredients**:
1. **Model Configuration** (`model_name: str`, `temperature: float`, `max_tokens: int`, `strict_mode: bool`).
   - `temperature = 0.0`–`0.2` produces focused, repeatable tool choices.
   - `temperature = 0.7`–`1.0` produces creative brainstorming text—dangerous for strict JSON tool calls!
2. **Prompt Templates** constructed dynamically by injecting user input, role instructions, and step budgets into multi-line strings.

### Worked Agentic Example: Escaping JSON Braces Inside F-Strings
Because LLMs often need JSON output instructions inside an f-string prompt, notice how `{` and `}` work:
```python
agent = "TriageAgent"
# Inside an f-string, literal { and } MUST be doubled as {{ and }}
prompt = f"""You are {agent}.
Return valid JSON matching: {{"intent": "<category>", "confidence": 0.95}}"""
```
Or keep the static JSON line as a normal string (without `f`) and concatenate/join lines cleanly.

### Token & Cost Estimation Math
LLM context limits and billing are measured in **tokens** (~4 characters in English on average):
- `estimated_tokens = max(1, len(text) // 4)` (using `//` guarantees an integer, and `max(1, ...)` ensures short non-empty prompts count as at least `1` token).
- `cost_usd = (estimated_tokens / 1000) * price_per_1k_tokens`.

---

## Part 3: Walkthrough of `example_01.py`

Open [example_01.py](example_01.py) and trace what happens line by line:
1. **Part A (`Simple Python Basics`):**
   - Creates `learner_name` (with extra leading/trailing spaces), `lessons_done` (`int`), `hours_studied` (`float`), and `is_ready` (`bool`).
   - Calls `.strip()` to clean `learner_name` into `clean_name`, then prints values and their runtime types (`type(x).__name__`).
2. **Part B (`Agentic Prompt & Telemetry`):**
   - Configures `agent_name`, `model_name`, `temperature = 0.1`, `max_steps = 4`, `strict_mode = True`.
   - Cleans `raw_user_ticket` with `.strip()` so accidental whitespace/newlines don't pollute the prompt.
   - Combines `system_prompt` and `user_prompt` into `full_prompt`.
   - Computes word count (`len(full_prompt.split())`), approximate token count (`len(full_prompt) // 4`), and estimated dollar cost formatted to 6 decimal places (`${estimated_cost_usd:.6f}`).

---

## Part 4: Guide for `exercise_01.py`

In [exercise_01.py](exercise_01.py), you implement two functions:

1. **`build_agent_prompt(agent_role, user_query, max_steps, allow_tools)`**
   - **Input example:** `("  Security Auditor  ", "  Check S3 bucket policy \n", 3, True)`
   - **Expected output:**
     ```text
     Role: Security Auditor
     ToolsEnabled: True
     MaxSteps: 3
     Query: Check S3 bucket policy
     ```
   - **Approach:** Strip both string parameters first, then return a single f-string with `\n` separators.

2. **`estimate_prompt_tokens(prompt_text)`**
   - **Edge case:** `""` or `"   "` (whitespace-only) must return `0`.
   - **Normal case:** `"hi"` (`len=2`, `2 // 4 == 0`) must return `1`; `"a" * 40` (`40 // 4 == 10`) returns `10`.
   - **Approach:** Check `if not prompt_text.strip(): return 0`, then `return max(1, len(prompt_text) // 4)`.

Run both files:
```bash
python module_01_python_agent_foundations/lessons/lesson_01_variables_prompts_and_state/example_01.py
python module_01_python_agent_foundations/lessons/lesson_01_variables_prompts_and_state/exercise_01.py
```

---

## Common Pitfalls

1. **Forgetting the `f` prefix:** `"{agent_name}"` prints literal `{agent_name}` instead of its value.
2. **Calling `.strip()` without saving the result:** `ticket.strip()` alone leaves `ticket` unchanged because strings are immutable.
3. **Mixing `str` and `int`:** `"4" + 1` raises `TypeError`; convert with `int("4")` first.
4. **Unescaped `{ }` inside f-strings:** Put `{{` and `}}` when an f-string needs literal JSON braces.

### Quick Check Questions
1. What is printed by `x = "  Hi  "; x.strip(); print(repr(x))`? *(Answer: `'  Hi  '` — strings are immutable unless reassigned!)*
2. What is the difference between `9 / 4` and `9 // 4`? *(Answer: `2.25` vs `2`.)*
3. Why do tool-calling agents prefer `temperature = 0.1` over `0.9`? *(Answer: Low temperature keeps tool selection and JSON formatting consistent.)*
