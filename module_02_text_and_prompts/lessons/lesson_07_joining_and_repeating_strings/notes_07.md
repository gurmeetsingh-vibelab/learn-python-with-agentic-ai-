# Lesson 07: Joining and Repeating Strings

- **Lesson Goal:** Combine strings using `+`, repeat patterns with `*`, wrap long strings cleanly with parentheses (no commas!), and measure text size with `len()`.
- **Estimated Time:** 20–25 minutes
- **Prerequisites:** Lesson 06 (`lesson_06_strings_quotes_and_escapes`)

> **Zero-Forward-Reference Note:** Every code snippet here uses only concepts from Lessons 01–07 (no string methods, no f-strings, no indexing/slicing, and no `if`/`for`/`def`).

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Snippet |
| :--- | :--- | :--- | :--- |
| **Concatenation (`+`)** | Glues two or more strings end-to-end | Snapping train cars together | `full = "Hi, " + "Ana"` |
| **Repetition (`*`)** | Repeats a string a whole number of times | Stamping the same symbol N times | `line = "=" * 20` |
| **Parenthesized joining** | Implicitly glues adjacent string literals inside `(...)` | Typing one long sentence across lines | `s = ("a " "b")` |
| **Comma trap (tuple)** | Putting a comma between strings inside `(...)` creates a tuple, not a string | Handing over a box of separate slips | `t = ("a", "b")  # NOT str!` |
| **`str(value)`** | Converts a number or bool into text so `+` can join it | Writing a number on a word card | `"Steps: " + str(4)` |
| **`len(text)`** | Counts total characters (including spaces & `\n`) | Counting every key press in a message | `size = len("hi!")` |
| **Divider banner** | A visual separator line printed between sections | A ruler line in a notebook | `print("-" * 30)` |
| **Token estimate** | Rough LLM size check (`len(text) // 4`) | Estimating pages from word count | `tok = len(p) // 4` |

---

## Part 1: Core Python — Step by Step

### 1. Joining Strings with `+` (Concatenation)
Notice that Python does **not** automatically add spaces between joined strings — you must include `" "` yourself.

```python
first = "Support"
second = "Agent"
label = first + " " + second
print(label)
```

Output:
```text
Support Agent
```

### 2. Repeating Strings with `*`
Multiply a string by an integer (`int`) to build clean divider banners or visual borders without holding down the `=` key.

```python
banner = "=" * 24
print(banner)
print("AGENT STATUS: READY")
print(banner)
```

Output:
```text
========================
AGENT STATUS: READY
========================
```

### 3. Mixing Strings and Numbers Requires `str()`
Python refuses to guess whether `"Steps: " + 4` should be math or text. Always wrap numbers with `str()` before concatenating.

```python
max_steps = 4
rule = "Max steps: " + str(max_steps)
print(rule)
```

Output:
```text
Max steps: 4
```

### 4. Parenthesized Multi-Line String Joining (NO Commas!)
Long lines are hard to read in a code editor. Wrap adjacent string literals inside `(...)` with **no commas** between lines — Python glues them into one single `str`. Remember trailing spaces!

```python
instruction = (
    "Be calm and clear. "
    "Answer in two sentences. "
    "Never invent facts."
)
print(instruction)
```

Output:
```text
Be calm and clear. Answer in two sentences. Never invent facts.
```

> **Warning:** If you accidentally add a comma after a line inside `(...)`, Python creates a **tuple** (a collection taught in Module 05) instead of a single string!

### 5. Measuring String Length with `len()`
`len()` counts **every** character — letters, digits, spaces, punctuation, and invisible `\n` newline characters.

```python
sample = "Hi!\nOK"
print("Length:", len(sample))
```

Output:
```text
Length: 6
```
Count them: `H`, `i`, `!`, `\n` (counts as 1 character!), `O`, `K` = 6 characters.

---

## Part 2: Agentic AI Connection

Real AI agents rarely send a single static sentence. Before calling a model, Python assembles a **multi-part prompt** from separate pieces: role instructions, formatting rules, divider lines, and the user's ticket.

It also checks **how big the prompt is** before sending it — because LLMs charge by tokens and enforce context limits. Using the beginner rule of thumb (~4 characters per token) from Module 01:

```python
role = "You are a helpful support agent."
ticket = "My password reset link expired."
prompt = role + "\n" + ("-" * 20) + "\n" + ticket
print(prompt)
print("Chars:", len(prompt))
print("Est. tokens:", len(prompt) // 4)
```

Output:
```text
You are a helpful support agent.
--------------------
My password reset link expired.
Chars: 85
Est. tokens: 21
```

Clean divider banners (`"=" * 44`) also make agent terminal logs much easier to scan during debugging.

---

## Part 3: Line-by-Line Walkthrough of `example_07.py`

- **Lines 5–9:** Creates `banner` (44 `=` signs) and `thin_line` (44 `-` signs) using `*`, then frames the title `SUPPORT AGENT PROMPT ASSEMBLER`.
- **Lines 12–16:** Uses `+` to concatenate `role_header` and `greeting`. Notice `"Hello, " + user_name + "!"` explicitly adds the comma, space, and exclamation point.
- **Lines 19–21:** Converts `max_steps` (`4`, an `int`) using `str(max_steps)` so `+` can join it to `"Max tool steps allowed: "`.
- **Lines 24–28:** Defines `system_instruction` using parenthesized multi-line joining with **no commas** and trailing spaces after the first two sentences.
- **Line 30:** Stores a short billing question in `user_ticket`.
- **Lines 33–41:** Assembles `full_prompt` using `+` and `\n` between the `SYSTEM:` block, `thin_line`, and the `USER:` block.
- **Lines 43–44:** Prints `full_prompt` and a closing `banner`.
- **Lines 47–50:** Computes `char_count = len(full_prompt)` (239 characters) and `approx_tokens = char_count // 4` (59 tokens, using floor division from Module 01), then prints both.

---

## Part 4: Common Errors & How to Fix Them

### 1. Joining a string and an integer directly
```python
"Max steps: " + 5
```
Verbatim Python 3.12 error:
```text
TypeError: can only concatenate str (not "int") to str
```
**Why & Fix:** Python does not auto-convert numbers during `+`. Wrap the number with `str()`: `"Max steps: " + str(5)`.

### 2. Multiplying a string by another string
```python
"=" * "5"
```
Verbatim Python 3.12 error:
```text
TypeError: can't multiply sequence by non-int of type 'str'
```
**Why & Fix:** `*` repeats a string only by an `int` (not a `str` or `float`). Write `"=" * 5`.

### 3. Accidental comma inside parenthesized joining (silent bug!)
```python
p = (
    "Line 1 "
    "Line 2",
    "Line 3"
)
print(type(p), p)
```
Actual Python 3.12 output:
```text
<class 'tuple'> ('Line 1 Line 2', 'Line 3')
```
**Why & Fix:** The comma turned `p` into a `tuple` instead of a `str`! Remove the comma so all lines glue into one string.

### 4. Forgetting spaces between joined pieces
```python
("Be polite." "Keep it brief.")
```
**Why & Fix:** Outputs `"Be polite.Keep it brief."`. Always put a trailing space inside the end of each line (or a leading space at the start of the next).

---

## Part 5: Quick Check Quiz

1. What does `"ab" * 3` evaluate to?
2. Why does `len("Hi\n!")` return `4`, not `5`?
3. What happens if you write `"Retry: " + 3`?
4. What accidental type does Python create if you put a comma inside `("a", "b")`?
5. How do you estimate token count from `prompt_text` using Module 01–02 tools?

### Answers
1. `"ababab"`.
2. `\n` is an escape sequence representing a **single** newline character: `H`, `i`, `\n`, `!` = 4 characters.
3. Python raises `TypeError: can only concatenate str (not "int") to str`. Fix with `str(3)`.
4. A `tuple` (not a `str`).
5. `len(prompt_text) // 4`.

### Mini Extension Challenge
Add a third section called `RULES:` to `solution_07.py` framed by `"*" * 30`, then print the new character count and estimated token count.

---

## Run Commands

```bash
python3 module_02_text_and_prompts/lessons/lesson_07_joining_and_repeating_strings/example_07.py
python3 module_02_text_and_prompts/lessons/lesson_07_joining_and_repeating_strings/exercise_07.py
python3 module_02_text_and_prompts/lessons/lesson_07_joining_and_repeating_strings/solution_07.py
```
