# Lesson 01: Variables, Types, F-Strings & Prompt Templates

---

## Part 1: Core Python — Variables, Types, F-Strings & Prompt Templates

### What Is a Variable?
Think of a **variable** as a labeled box in your computer's memory where you store a piece of information so you can reuse or change it later.

In Python, you create a variable using the **`=` (assignment)** sign:
```python
name = "Asha"
age = 24
```
Read `name = "Asha"` from right to left: *"Take the text `"Asha"` and store it inside the label `name`."*

You can display any variable on screen using `print(...)`:
```python
print(name)  # Output: Asha
print(age)   # Output: 24
```

### The 4 Core Basic Data Types in Python
Every value in Python has a **type**. You do not have to declare the type manually—Python figures it out automatically:

| Type | Full Name | What It Stores | Everyday Simple Example |
| :--- | :--- | :--- | :--- |
| `str` | String | Text inside quotes (`"..."` or `'...'`) | `city = "Bengaluru"` |
| `int` | Integer | Whole numbers (no decimal point) | `items = 3` |
| `float` | Floating-point | Numbers with a decimal point | `price = 49.50` |
| `bool` | Boolean | Truth values: only `True` or `False` | `is_logged_in = True` |

> **Note:** `True` and `False` must start with a capital `T` and `F` in Python (`true` will cause an error).

You can check the type of any variable using `type(...)`:
```python
print(type("Asha"))   # <class 'str'>
print(type(24))       # <class 'int'>
print(type(49.50))    # <class 'float'>
print(type(True))     # <class 'bool'>
```

### Simple Operations & F-Strings
You can do math with `int` and `float`:
```python
apples = 4
price_per_apple = 1.5
total = apples * price_per_apple  # 6.0
```

To combine text and variables cleanly into one message, Python uses **f-strings** (formatted string literals). Just put the letter `f` right before the opening quote and wrap variable names inside `{ }`:
```python
user = "Asha"
score = 92
message = f"Hello {user}, your score is {score}!"
print(message)  # Hello Asha, your score is 92!
```

You can also clean up messy text using built-in **string methods**:
- `.strip()` removes extra spaces and newlines (`\n`) from the start and end: `"  hi  ".strip()` -> `"hi"`
- `.lower()` converts text to lowercase: `"YES".lower()` -> `"yes"`
- `len(text)` counts how many characters are in a string: `len("hello")` -> `5`

---

## Part 2: Why This Matters in Agentic AI

Before an AI agent can think, plan, or call tools, it needs **configuration** (which model to use, how creative it should be, how many steps it is allowed) and **prompts** (clear instructions filled with live user input).

| Type | Agentic AI Usage |
| :--- | :--- |
| `str` | System prompts, user tickets, model names (`"gemini-2.5-flash"`) |
| `int` | `max_steps = 4`, token counts, retry limits |
| `float` | `temperature = 0.1` (low = focused/predictable), confidence scores (`0.0`–`1.0`) |
| `bool` | Safety switches like `strict_mode = True` or `require_approval = True` |

### Building Agent Prompts with F-Strings
```python
agent_name = "OpsTriageAgent"
temperature = 0.1
max_steps = 4
ticket_text = "Payment failed with error E402"

prompt = f"""You are {agent_name}.
Analyze the following ticket and pick ONE tool:
Ticket: {ticket_text}
Max steps remaining: {max_steps}"""
```

You can also format decimals nicely inside `{ }`:
- `f"{confidence:.2f}"` formats `0.8765` as `"0.88"` (2 decimal places).
- `f"{cost_usd:.6f}"` formats tiny API costs cleanly (6 decimal places).

### Quick Token Estimation
LLM APIs charge and measure limits in **tokens** (roughly 4 characters per English word/piece). Using `len(text) // 4` (`//` is integer division—it drops the remainder) gives a fast approximation.

---

## Part 3: Walkthrough of `example_01.py`

In [example_01.py](example_01.py):
1. **Part A (Simple Basics):** Demonstrates creating `str`, `int`, `float`, and `bool` variables, formatting a greeting with an f-string, and cleaning text with `.strip()`.
2. **Part B (Agentic Prompt & Telemetry):**
   - Stores agent settings (`agent_name`, `model_name`, `temperature`, `max_steps`, `strict_mode`).
   - Cleans noisy user input (`raw_user_ticket.strip()`).
   - Joins `system_prompt` and `user_prompt` into `full_prompt`.
   - Estimates word count (`len(full_prompt.split())`), token count (`len(full_prompt) // 4`), and estimated API cost in USD.

---

## Part 4: Guide for `exercise_01.py`

Open [exercise_01.py](exercise_01.py) and complete two functions:
1. `build_agent_prompt(agent_role, user_query, max_steps, allow_tools)`:
   - Clean `agent_role` and `user_query` with `.strip()`.
   - Return a 4-line f-string matching the exact labels (`Role:`, `ToolsEnabled:`, `MaxSteps:`, `Query:`).
2. `estimate_prompt_tokens(prompt_text)`:
   - Check if `prompt_text.strip() == ""` -> if empty, return `0`.
   - Otherwise compute `len(prompt_text) // 4`, and use `max(1, ...)` so short non-empty strings like `"hi"` return at least `1`.

Run `example_01.py` and `exercise_01.py`:
```bash
python module_01_python_agent_foundations/lessons/lesson_01_variables_prompts_and_state/example_01.py
python module_01_python_agent_foundations/lessons/lesson_01_variables_prompts_and_state/exercise_01.py
```

---

## Common Pitfalls

1. **Forgetting the `f` prefix:** `"{agent_name}"` prints literally `{agent_name}` unless you write `f"{agent_name}"`.
2. **Mixing `str` and `int` in math:** `"5" + 1` raises `TypeError`. Convert text numbers with `int("5")` or `float("5.5")`.
3. **Unescaped braces inside an f-string:** Inside an f-string, Python treats `{` and `}` as variable placeholders. If you want literal JSON braces inside an f-string, double them (`{{` and `}}`). In a normal string (no `f`), write single `{` and `}`.

### Quick Check Questions
1. What are the 4 basic Python types, and which one holds `True`/`False`?
2. Why do production tool-calling agents usually use `temperature = 0.1` instead of `0.9`?
3. What does `raw_text.strip()` do before sending a user prompt to an agent?
