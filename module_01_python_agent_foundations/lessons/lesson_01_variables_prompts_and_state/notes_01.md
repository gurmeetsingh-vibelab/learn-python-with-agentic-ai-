# Lesson 01: Variables, Types, F-Strings & Prompt Templates

---

## Glossary: Key Terms Used in This Lesson (With Explanations & Examples)

| Term | Plain-English Explanation | Concrete Example |
| :--- | :--- | :--- |
| **Variable** | A named label attached to a value in memory so you can reuse or update it later. | `agent_name = "TriageBot"` |
| **Assignment (`=`)** | Evaluates the right side first, then attaches the left-side variable name to that value (NOT mathematical equality!). | `max_steps = 4; max_steps = max_steps + 1` -> `5` |
| **Data Type** | The kind of value stored: `str` (text), `int` (whole number), `float` (decimal), `bool` (True/False). | `type(0.1).__name__` -> `"float"` |
| **Immutable** | Cannot be modified in place—methods like `.strip()` return a **new** string instead of changing the original. | `clean = raw.strip()` |
| **Method** | A built-in action attached to a value using a dot `.` (`text.strip()`, `text.split()`). | `"  hi  ".strip()` -> `"hi"` |
| **Escape Character (`\n`)** | A special backslash sequence inside strings; `\n` inserts a **newline** (line break). | `"Line 1\nLine 2"` |
| **F-String** | A string starting with `f"..."` that embeds variables, expressions, and formatting rules directly inside `{ }`. | `f"Cost=${0.0005:.4f}"` -> `"Cost=$0.0005"` |
| **Floor Division (`//`)** | Divides two numbers and drops the decimal remainder, returning a whole `int`. | `10 // 4` -> `2` (whereas `10 / 4` -> `2.5`) |
| **Function (`def`)** | A named, reusable block of code (`def main() -> None:`). Covered in detail in Lesson 03. | `def greet() -> None: print("Hi")` |
| **Comment (`#`) / Docstring (`"""`)** | Notes ignored by Python (`#`) or multi-line documentation (`"""..."""`) explaining what code does. | `# Low temp keeps tool choices steady` |
| **LLM** | Large Language Model—an AI engine (like Gemini, GPT, or Claude) that predicts text/JSON from a prompt. | `"gemini-2.5-flash"` |
| **System vs. User Prompt** | `system_prompt` sets permanent rules/role; `user_prompt` carries the current user's ticket or question. | `"You are SupportTriageBot..."` |
| **Temperature** | A setting (`0.0`–`1.0+`) controlling randomness: `0.1` = focused/consistent; `0.9` = creative/varied. | `temperature = 0.1` |
| **Token** | A piece of a word (~4 English characters on average) used by LLMs to measure length limits and API cost. | `len(text) // 4` |

---

## Part 1: Core Python — Variables, Types, Strings & F-Strings

### 1.1 How a Computer Remembers Things: Variables & Execution Order
When you press Enter to run `python my_file.py`, Python acts like a careful reader moving **from the top of the file to the bottom, one line at a time**.
Any line starting with `#` is a **comment**—Python skips it completely, because it is meant only for human readers. Triple-quoted text (`"""..."""`) at the top of a file or function is a **docstring**, which documents what the file or function is for.

To remember information as your program runs, you store it in **variables**. Think of a variable as a sticky-note label placed on a box in memory. Whenever you use the **`=`** sign, Python always evaluates the **right side first**, computes a value, and then sticks the **left-side name** onto that value:

```python
max_steps = 4
max_steps = max_steps + 1   # Step 1: 4 + 1 = 5. Step 2: re-attach `max_steps` to 5.
print(max_steps)            # Output: 5
```
Notice why `=` in Python is called **assignment**, not "equals": in math, `x = x + 1` makes no sense, whereas in programming it simply means *"take the current value of `x`, add 1, and store the new result back under `x`."* (Later, in Lesson 02, we use `==` when we want to *ask* if two things are equal.)

**Naming Conventions (`snake_case`):**
- Variable names may contain letters, digits, and underscores (`_`), cannot start with a digit (`1step` is illegal), and cannot contain spaces.
- Python is case-sensitive (`step` and `Step` are completely different labels).
- Python engineers use lowercase words joined by underscores (`raw_user_ticket`, `clean_ticket`), and ALL_CAPS for constants (`DEFAULT_TIMEOUT = 30`).

### 1.2 The 4 Core Primitive Data Types
Every value in Python belongs to a **type** so the computer knows what operations make sense on it (you can multiply two numbers, for example, while multiplying two sentences makes no sense). You can inspect any value's type using `type(x).__name__`:

| Type | Full Name | Example | What It Represents |
| :--- | :--- | :--- | :--- |
| `str` | String | `"hello"`, `'E402'` | Text wrapped in matching quotes |
| `int` | Integer | `0`, `4`, `-12`, `10_000` | Whole numbers with no decimal point |
| `float` | Floating-point | `0.1`, `3.14`, `-0.005` | Decimal numbers |
| `bool` | Boolean | `True`, `False` | Logical truth values (capital `T` and `F` required) |

**Type Conversion (Casting):**
Data entering your program from a keyboard, file, or web request almost always arrives as text (`str`). Before doing math on `"5"`, convert it explicitly:
```python
steps = int("5")      # "5" -> 5
temp = float("0.1")   # "0.1" -> 0.1
code = str(503)       # 503 -> "503"
```

### 1.3 Strings, Quotes, `\n` & Immutability
Strings in Python are **immutable**—once created, the characters inside a string cannot be altered in place. When you call a **method** like `.strip()` (which removes spaces, tabs, and newlines from both ends), Python hands back a **brand-new cleaned string** and leaves the original untouched. If you forget to save it into a variable, your cleanup disappears!

```python
raw = "   Hello World  \n"
clean = raw.strip()        # Must save the returned string!
print(repr(raw))           # '   Hello World  \n' (unchanged)
print(repr(clean))         # 'Hello World'
```

Two practical string rules you will use constantly:
1. **Mixing `'...'` and `"..."` quotes:** If your text itself contains double quotes (such as JSON `"intent"`), wrap the outer string in single quotes `'...'` so Python knows where the string starts and ends.
2. **Parenthesized Multi-Line Joining:** Inside parentheses `( ... )`, placing strings on consecutive lines **without commas** glues them into one `str`:
   ```python
   prompt = (
       "Line 1\n"
       "Line 2"
   )
   ```
   *(Be careful: putting a comma at the end of a line inside `(...)` creates a `tuple`, not a `str`!)*

### 1.4 Arithmetic (`/` vs `//`) & F-Strings
Normal division `/` always returns a decimal `float` (`10 / 4 == 2.5`), whereas **floor division `//`** drops the remainder and returns a whole `int` (`10 // 4 == 2`).

To weave variables and numbers smoothly into text, Python provides **f-strings** (formatted string literals). Put `f` right before the opening quote and place expressions inside `{ }`:
```python
temperature = 0.1
cost = 0.0000335

print(f"temp={temperature:.1f}")   # temp=0.1       (1 decimal place)
print(f"cost=${cost:.6f}")         # cost=$0.000034 (6 decimal places, rounded)
```
If you need literal curly braces inside an f-string (such as JSON), double them as `{{` and `}}`. Inside a normal string (no `f`), single `{` and `}` stay literal.

---

## Part 2: Agentic AI Concepts Explained Simply (With Examples & Output)

### 2.1 Why an AI Agent Is More Than a Plain Chatbot
Think of a plain chatbot like someone answering a single trivia question from memory: you ask once, it replies once, and the conversation is over.
An **AI Agent**, by contrast, is a software system built around an LLM that can **plan across multiple steps**, follow **strict machine-readable rules**, use external tools, and monitor its own **token and cost budget**.

To make an LLM behave reliably as an agent rather than a creative storyteller, every request you send to the model starts with two carefully engineered pieces:
1. **Model Configuration** (`temperature`, `max_steps`, `strict_mode`):
   - `temperature = 0.1` tells the model to stay focused and predictable—essential when emitting JSON or choosing tools (high values like `0.9` cause creative drift and broken JSON).
   - `max_steps = 4` sets a safety ceiling so the agent cannot loop forever.
2. **Structured Prompt Templates** (`system_prompt` + `user_prompt`):
   - Separating permanent system rules from untrusted, messy user input keeps prompts clean, readable, and easy to maintain.

### 2.2 Example 1: Building a Clean Agent Prompt Template
Watch how cleaning raw input and combining `system_prompt` + `user_prompt` produces a clean prompt ready for an LLM:

```python
agent_name = "SupportTriageBot"
temperature = 0.1
max_steps = 4

raw_ticket = "   My invoice #INV-9921 shows a double charge!  \n"
clean_ticket = raw_ticket.strip()

system_prompt = (
    f"You are {agent_name}.\n"
    f"Config -> temperature={temperature:.1f}, max_steps={max_steps}\n"
    'Respond strictly in JSON: {"intent": "<category>", "confidence": 0.95}'
)
full_prompt = f"{system_prompt}\n\nCustomer Ticket: {clean_ticket}"
print(full_prompt)
```
**Output:**
```text
You are SupportTriageBot.
Config -> temperature=0.1, max_steps=4
Respond strictly in JSON: {"intent": "<category>", "confidence": 0.95}

Customer Ticket: My invoice #INV-9921 shows a double charge!
```

### 2.3 Example 2: Estimating Tokens & API Cost Before Calling the Model
LLM providers enforce context limits and charge money based on **tokens** (roughly 4 English characters per token). By estimating tokens *before* sending the prompt, an agent runtime can log telemetry and avoid unexpected bills:

```python
prompt_text = "Role: SupportAgent\nQuery: Check invoice #INV-9921"
word_count = len(prompt_text.split())
estimated_tokens = max(1, len(prompt_text) // 4)
estimated_cost_usd = (estimated_tokens / 1000) * 0.0005

print(f"Words: {word_count}")
print(f"Estimated tokens: {estimated_tokens}")
print(f"Estimated cost: ${estimated_cost_usd:.6f}")
```
**Output:**
```text
Words: 6
Estimated tokens: 12
Estimated cost: $0.000006
```

---

## Practice: Run the Example & Exercise

All step-by-step code explanations, syntax notes, and worked examples are documented directly inside the Python files:

```bash
python module_01_python_agent_foundations/lessons/lesson_01_variables_prompts_and_state/example_01.py
python module_01_python_agent_foundations/lessons/lesson_01_variables_prompts_and_state/exercise_01.py
```

---

## Common Pitfalls

1. **Forgetting the `f` prefix:** `"{agent_name}"` prints literal `{agent_name}` instead of its value.
2. **Adding commas inside parenthesized multi-line strings:** `("a\n", "b")` creates a `tuple`, not a `str`.
3. **Calling `.strip()` without reassigning:** `ticket.strip()` alone leaves `ticket` unchanged.
4. **Mixing `str` and `int`:** `"4" + 1` raises `TypeError`; convert with `int("4")` first.

### Quick Check Questions
1. What is printed by `x = "  Hi  "; x.strip(); print(repr(x))`? *(Answer: `'  Hi  '` — strings are immutable until saved back!)*
2. What is the difference between `9 / 4` and `9 // 4`? *(Answer: `2.25` vs `2`.)*
3. Why do tool-calling agents prefer `temperature = 0.1` over `0.9`? *(Answer: Low temperature keeps tool selection and JSON formatting consistent.)*
4. What does `max(1, len("hi") // 4)` evaluate to, and why use `max(1, ...)`? *(Answer: `1`, because `2 // 4 == 0`, and non-empty prompts still count as at least 1 token.)*
