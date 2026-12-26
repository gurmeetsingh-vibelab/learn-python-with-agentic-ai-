# Lesson 09: F-Strings and Formatting

- **Lesson Goal:** Build clean, dynamic prompts and aligned telemetry readouts using f-strings (`f"{var}"`), inline expressions, decimal/comma specifiers, literal JSON braces (`{{ }}`), `!r`, and alignment (`<10`, `>10`).
- **Estimated Time:** 25 minutes
- **Prerequisites:** Lesson 08 (`lesson_08_string_methods_and_immutability`)

> **Zero-Forward-Reference Note:** Every code snippet here uses only concepts from Lessons 01–09 (no indexing/slicing, no `.find()`, and no `if`/`for`/`def`).

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Snippet |
| :--- | :--- | :--- | :--- |
| **F-string (`f"..."`)** | Formatted string literal that plugs values directly into `{}` slots | A mail-merge template with blank fields | `f"Hi {name}"` |
| **Interpolation (`{var}`)** | Replacing a `{}` placeholder with a variable's value | Stamping a real name onto a badge | `f"Bot: {agent}"` |
| **Inline expression** | Math or method calls evaluated right inside `{}` | Calculating a sum directly on an invoice | `f"{a + b}"` |
| **Format specifier (`:...`)** | Mini formatting code after a colon inside `{}` | Telling a spreadsheet how to display numbers | `f"{cost:.6f}"` |
| **Fixed decimals (`:.2f`, `:.6f`)** | Shows exactly 2 or 6 digits after the decimal point | Showing dollars (`$1.20`) or micro-costs | `f"{1.4832:.2f}"` |
| **Thousands separator (`:,`)** | Adds commas to large integers for readability | Writing `1,280` instead of `1280` | `f"{1280:,}"` |
| **Literal braces (`{{`, `}}`)** | Prints real `{` and `}` characters inside an f-string | Escaping curly braces for JSON output | `f'{{"ok": true}}'` |
| **Repr flag (`!r`)** | Prints a value with quotes & hidden escapes visible (`\n`, spaces) | Turning on X-ray vision for invisible spaces | `f"{raw!r}"` |
| **Alignment (`<10`, `>10`)** | Pads text to width 10, left-aligned (`<`) or right-aligned (`>`) | Lining up columns in a receipt | `f"{'In':<10} | {5:>10}"` |
| **Telemetry** | Measurements like token count, latency, and API cost | The dashboard gauges inside an airplane | `f"${cost:.6f}"` |

---

## Part 1: Core Python — Step by Step

### 1. Basic Interpolation and Inline Expressions
Put `f` right before the opening quote, then drop variables, math, or method calls directly inside `{ }`. No `str()` conversion needed!

```python
agent = "HelperBot"
inp = 800
out = 200
print(f"{agent} processed {inp + out} tokens.")
print(f"Upper: {agent.upper()}")
```

Output:
```text
HelperBot processed 1000 tokens.
Upper: HELPERBOT
```

### 2. Number Formatting: `:.2f`, `:.6f`, and `:,`
API costs are tiny fractions of a dollar (`0.000396`), while token counts grow into the thousands. Format specs keep both crystal clear.

```python
tokens = 1620
latency = 1.4832
cost = 0.000396
print(f"Tokens: {tokens:,}")
print(f"Latency: {latency:.2f}s")
print(f"Cost: ${cost:.6f}")
```

Output:
```text
Tokens: 1,620
Latency: 1.48s
Cost: $0.000396
```

### 3. Double Braces `{{ }}` for Literal JSON
Because `{ }` opens a placeholder in an f-string, double them (`{{` and `}}`) whenever you need literal curly braces — such as JSON schemas inside prompts!

```python
user_email = "maya@acme.io"
json_example = f'{{"sender": "{user_email}", "status": "open"}}'
print(json_example)
```

Output:
```text
{"sender": "maya@acme.io", "status": "open"}
```

### 4. Debugging Invisible Characters with `!r`
Regular printing hides trailing spaces and turns `\n` into an actual line break. Adding `!r` exposes the exact raw string representation.

```python
raw = "  maya@acme.io \n"
print(f"Normal: [{raw}]")
print(f"Repr  : {raw!r}")
```

Output:
```text
Normal: [  maya@acme.io 
]
Repr  : '  maya@acme.io \n'
```

### 5. Alignment (`<10` Left, `>10` Right)
Combine alignment with number formatting to align clean terminal tables:

```python
print(f"{'Metric':<10} | {'Value':>10}")
print("-" * 23)
print(f"{'Tokens':<10} | {1620:>10,}")
print(f"{'Cost':<10} | ${0.000396:>9.6f}")
```

Output:
```text
Metric     |      Value
-----------------------
Tokens     |      1,620
Cost       | $ 0.000396
```
Notice `9.6f` plus the `$` character fills `1 + 9 = 10` characters, lining up neatly with `10`!

---

## Part 2: Agentic AI Connection

F-strings power two everyday jobs in Agentic AI code:
1. **Dynamic prompt templates:** Injecting the agent's name, cleaned customer email, and user message directly into a multi-line prompt — while keeping literal JSON braces intact with `{{ }}`.
2. **Token & cost telemetry:** Printing readable dashboards showing token counts (`:,`), latency (`:.2f`), and micro-dollar API costs (`:.6f`) lined up in clean columns.

When a prompt breaks unexpectedly because of a sneaky newline (`\n`) from `input()` or a file, `{raw_user!r}` reveals it immediately!

---

## Part 3: Line-by-Line Walkthrough of `example_09.py`

- **Lines 4–8:** Sets `agent_name`, `model_name`, `raw_user` (messy spaces + `\n`), `clean_user = raw_user.strip().lower()`, and `ticket_text`.
- **Lines 10–14:** Defines telemetry values: `prompt_tokens = 1280`, `completion_tokens = 340`, token prices per 1M tokens, and `latency_seconds = 1.4832`.
- **Lines 17–22:** Calculates `cost_usd` (`0.000396`), prints the agent/model/user summary, and prints `{prompt_tokens + completion_tokens:,}` (`1,620`).
- **Line 25:** Displays `Latency: 1.48s | Cost: $0.000396` using `:.2f` and `:.6f`.
- **Lines 28–29:** Uses `!r` to compare `raw_user` (`'  maya.lin@acme.io \n'`) against `clean_user` (`'maya.lin@acme.io'`).
- **Lines 32–36:** Builds a triple-quoted f-string prompt template. Inside it, `{agent_name}`, `{clean_user}`, and `{ticket_text}` interpolate values while `{{` and `}}` render literal JSON braces.
- **Lines 39–45:** Prints an aligned telemetry table using `<10` for metric names and `>10` (or `>9` after `$`) for values, with `:,`, `:.2f`, and `:.6f`.

---

## Part 4: Common Errors & How to Fix Them

### 1. Single curly braces for JSON inside an f-string
```python
name = "Bot"
f'{"agent": "{name}"}'
```
Verbatim Python 3.12 error:
```text
SyntaxError: f-string: expecting '}', or format specs
```
**Why & Fix:** Python tries to parse `"agent": "{name}"` as a Python expression. Double the literal JSON braces: `f'{{"agent": "{name}"}}'`.

### 2. Using a float format specifier on a string
```python
x = "hello"
f"{x:.2f}"
```
Verbatim Python 3.12 error:
```text
ValueError: Unknown format code 'f' for object of type 'str'
```
**Why & Fix:** `:.2f` works only on numbers (`int`/`float`). Convert first (`float(x)`) if the text holds digits, or remove `:.2f`.

### 3. Typo in a variable name inside `{}`
```python
f"Agent: {agnt_name}"
```
Verbatim Python 3.12 error:
```text
NameError: name 'agnt_name' is not defined
```
**Why & Fix:** Every identifier inside `{}` must match an existing variable name exactly. Fix spelling to `agent_name`.

### 4. Forgetting the `f` prefix (silent bug!)
```python
name = "Bot"
print("Agent: {name}")
```
Actual Python 3.12 output:
```text
Agent: {name}
```
**Why & Fix:** Without `f` before the quote, Python treats `{name}` as plain text. Write `f"Agent: {name}"`.

---

## Part 5: Quick Check Quiz

1. What does `f"{1234567:,}"` print?
2. How do you print a literal `{` and `}` inside an f-string?
3. What does `{raw_text!r}` show that `{raw_text}` hides?
4. In `f"{'Cost':<10}"`, which side are the extra spaces added to?
5. Why is `:.6f` better than `:.2f` for single LLM API call costs?

### Answers
1. `1,234,567`.
2. Double them: `{{` and `}}`.
3. Surrounding quotes plus invisible characters like `\n`, `\t`, and trailing spaces.
4. The **right** side (`'Cost      '`), because `<` left-aligns the text.
5. Single calls often cost fractions of a cent (e.g., `$0.000396`); `:.2f` would round that down to `$0.00`.

### Mini Extension Challenge
Add a fifth row called `Total` to the telemetry table in `example_09.py` displaying `prompt_tokens + completion_tokens` right-aligned with a comma separator.

---

## Run Commands

```bash
python3 module_02_text_and_prompts/lessons/lesson_09_f_strings_and_formatting/example_09.py
python3 module_02_text_and_prompts/lessons/lesson_09_f_strings_and_formatting/exercise_09.py
python3 module_02_text_and_prompts/lessons/lesson_09_f_strings_and_formatting/solution_09.py
```
