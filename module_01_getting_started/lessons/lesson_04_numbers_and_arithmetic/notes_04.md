# Lesson 04: Numbers & Arithmetic

- **Lesson Goal:** Use Python's arithmetic operators (`+`, `-`, `*`, `/`, `//`, `%`, `**`), follow operator order (PEMDAS) with parentheses, and format noisy decimals using `round()`.
- **Estimated Time:** 25–30 minutes
- **Prerequisites:** Lesson 01 (`print()`), Lesson 02 (variables and constants), Lesson 03 (`int` and `float`)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Snippet |
| :--- | :--- | :--- | :--- |
| **`+` (add)** | Adds two numbers together. | Adding items onto a receipt. | `10 + 5` → `15` |
| **`-` (subtract)** | Subtracts the right number from the left. | Spending money from a budget. | `10 - 3` → `7` |
| **`*` (multiply)** | Multiplies two numbers. | Cost per item times quantity. | `4 * 3` → `12` |
| **`/` (true division)** | Divides and **always** returns a `float` (even if exact). | Splitting a pizza evenly into decimal slices. | `10 / 2` → `5.0` |
| **`//` (floor division)** | Divides and drops the decimal part (rounds **down** to a whole number). | Counting how many full 4-pack boxes you can fill. | `10 // 4` → `2` |
| **`%` (modulo / remainder)** | Gives what is **left over** after whole-number division. | Loose items left after filling full boxes. | `10 % 4` → `2` |
| **`**` (exponent / power)** | Raises the left number to the power of the right number. | Doubling wait time again and again: `2 * 2 * 2`. | `2 ** 3` → `8` |
| **PEMDAS (order of operations)** | Rules for which math runs first: **P**arentheses, **E**xponents, **M**ultiply/**D**ivide (`*`, `/`, `//`, `%`), **A**dd/**S**ubtract (`+`, `-`). | Following math priority rules on a calculator. | `(2 + 3) * 4` → `20` |
| **`round(number, digits)`** | Rounds a decimal number to the given number of decimal places. | Rounding a gas receipt to cents. | `round(3.14159, 2)` → `3.14` |
| **Token (AI term)** | A small chunk of text (roughly **4 characters** in English) that an AI model reads and bills by. | Syllables or Lego bricks of text. | `prompt_chars // 4` |
| **Exponential backoff** | Waiting longer between retries (`2`, `4`, `8`, `16` seconds...) so you don't overwhelm a busy API. | Knocking again, waiting twice as long each time. | `2 ** 3` → `8` |

---

## Part 1: Core Python — Step by Step

### Step 1: The four everyday operators (`+`, `-`, `*`, `/`)

```python
print("Add:", 12 + 8)
print("Subtract:", 12 - 8)
print("Multiply:", 12 * 8)
print("Divide:", 12 / 4)
```

**Exact output:**
```text
Add: 20
Subtract: 4
Multiply: 96
Divide: 3.0
```

**What happened:**
- Notice `12 / 4` prints **`3.0`** (a `float`), NOT `3`! Regular division `/` in Python **always** gives a `float`.

### Step 2: Whole-number division (`//`) and remainder (`%`)

These two work together as a pair:

```python
print("10 // 4 =", 10 // 4)
print("10 % 4 =", 10 % 4)
print("Check:", (10 // 4) * 4 + (10 % 4))
```

**Exact output:**
```text
10 // 4 = 2
10 % 4 = 2
Check: 10
```

**What happened:**
- `4` fits into `10` **2** full times (`//`).
- There are **2** left over (`%`).
- Together: `2 * 4 + 2 = 10`!

### Step 3: Exponents (`**`)

```python
print("2 ** 1 =", 2 ** 1)
print("2 ** 2 =", 2 ** 2)
print("2 ** 3 =", 2 ** 3)
print("2 ** 4 =", 2 ** 4)
```

**Exact output:**
```text
2 ** 1 = 2
2 ** 2 = 4
2 ** 3 = 8
2 ** 4 = 16
```

**What happened:**
- `2 ** 3` means `2 * 2 * 2 = 8`.
- Watch out! Do **not** use `^` for exponents in Python — `2 ^ 3` does a completely different operation and silently returns `1`!

### Step 4: Order of operations (PEMDAS) and parentheses

Python does **not** just evaluate math left to right — it follows PEMDAS:

```python
print("Without parentheses:", 2 + 3 * 4)
print("With parentheses:", (2 + 3) * 4)
```

**Exact output:**
```text
Without parentheses: 14
With parentheses: 20
```

**What happened:**
- `2 + 3 * 4` multiplies `3 * 4 = 12` first, then adds `2` → `14`.
- `(2 + 3) * 4` computes `2 + 3 = 5` first, then multiplies by `4` → `20`.
- When in doubt, add parentheses to make your intention impossible to misread!

### Step 5: Cleaning up decimal noise with `round()`

Computers store decimals in binary, which occasionally leaves tiny trailing digits like `0.00040500000000000003`. Use `round(value, decimals)` for clean display:

```python
raw_cost = 0.0014249999999999998
print("Raw:", raw_cost)
print("Rounded (6):", round(raw_cost, 6))
print("Rounded (4):", round(raw_cost, 4))
```

**Exact output:**
```text
Raw: 0.0014249999999999998
Rounded (6): 0.001425
Rounded (4): 0.0014
```

**What happened:**
- `round(raw_cost, 6)` keeps up to 6 decimal places.
- `round()` does **not** change `raw_cost` itself unless you reassign it (for example, `cost = round(cost, 6)`).

---

## Part 2: Agentic AI Connection

AI APIs charge **per token** (not per message), and input tokens (your prompt) often cost less than output tokens (the AI's reply).

Engineers use the exact operators from this lesson every single day:
1. **Token estimate:** `prompt_chars // 4` gives a fast, offline rule-of-thumb estimate (about 4 English characters per token). *(In Module 02, Lesson 07, you will learn `len()` to count a string's characters automatically instead of typing the number yourself!)*
2. **Leftover characters:** `prompt_chars % 4` shows the partial chunk left over.
3. **API cost formula:** `(tokens / 1000) * rate_per_1k` converts tokens into USD.
4. **Budget tracking:** `daily_budget - projected_daily_cost` tells you how much headroom remains.
5. **Retry backoff:** `2 ** retry_number` spaces out retries (`2`, `4`, `8`, `16` seconds) when an API is temporarily busy.

```python
prompt_chars = 800
tokens = prompt_chars // 4
cost = (tokens / 1000) * 0.0025
print("Tokens:", tokens, "| Cost (USD):", round(cost, 6))
```

**Exact output:**
```text
Tokens: 200 | Cost (USD): 0.0005
```

---

## Part 3: Line-by-Line Walkthrough of `example_04.py`

Open [`example_04.py`](example_04.py) and trace the numbers step by step.

- **Lines 4–7 (Pricing constants):**
  - `CHARS_PER_TOKEN = 4`
  - `INPUT_RATE_PER_1K = 0.0025` (USD per 1,000 input tokens)
  - `OUTPUT_RATE_PER_1K = 0.01` (USD per 1,000 output tokens)
- **Lines 9–12 (Character counts):** `prompt_chars = 650`, `reply_chars = 410`, `total_chars = 1060`.
- **Lines 14–19 (Token math):**
  - `650 // 4` → `162` input tokens; `650 % 4` → `2` leftover characters.
  - `410 // 4` → `102` output tokens; `410 % 4` → `2` leftover characters.
  - `total_tokens = 162 + 102` → `264`.
- **Lines 21–24 (Cost math):**
  - `input_cost = (162 / 1000) * 0.0025` → `0.00040500000000000003` (classic binary float artifact!).
  - `output_cost = (102 / 1000) * 0.01` → `0.0010199999999999999`.
  - `total_cost` → `0.0014249999999999998`.
- **Lines 26–33 (Daily projection & retry backoff):**
  - `projected_daily_cost = total_cost * 500` → `0.7125`.
  - `budget_left = 1.00 - projected_daily_cost` → `0.2875`.
  - `retry_backoff_seconds = 2 ** 3` → `8`.
- **Lines 35–51 (Printing):** Prints raw values next to `round(..., 6)` and `round(..., 4)` so you can see exactly why `round()` matters!

**Exact full output of `example_04.py`:**
```text
=== TOKEN ESTIMATE ===
Total characters: 1060
Input tokens: 162 | leftover chars: 2
Output tokens: 102 | leftover chars: 2
Total tokens: 264

=== API COST ESTIMATE (USD) ===
Input cost (raw): 0.00040500000000000003
Output cost (raw): 0.0010199999999999999
Total cost (raw): 0.0014249999999999998
Total cost (6 decimals): 0.001425

=== DAILY PROJECTION ===
Projected cost for 500 runs: 0.7125
Remaining daily budget: 0.2875
Backoff after 3 retries (seconds): 8
```

---

## Part 4: Common Errors & How to Fix Them

### 1. Dividing by zero (`/`, `//`, or `%`)
```python
print(100 / 0)
```
**Verbatim Python error:**
```text
ZeroDivisionError: division by zero
```
And for floor division or modulo:
```python
print(100 // 0)
```
**Verbatim Python error:**
```text
ZeroDivisionError: integer division or modulo by zero
```
- **Why it happened:** Division by zero is mathematically undefined.
- **Fix:** Always make sure the right-hand divisor is never `0`.

### 2. Using `^` instead of `**` for exponents
```python
print(2 ^ 3)
```
**Actual output (NO error — silent bug!):**
```text
1
```
- **Why it happened:** In Python, `^` is bitwise XOR, **not** exponentiation.
- **Fix:** Always use double-star `**` for powers: `2 ** 3` → `8`.

### 3. Passing a string to `round()`
```python
print(round("3.14", 1))
```
**Verbatim Python error:**
```text
TypeError: type str doesn't define __round__ method
```
- **Why it happened:** `"3.14"` is text (`str`), not a number.
- **Fix:** Remove the quotes: `round(3.14, 1)` → `3.1` (in Lesson 05 you will learn `float("3.14")`).

### 4. Forgetting parentheses in a formula
```python
print("Wrong average:", 10 + 20 / 2)
print("Right average:", (10 + 20) / 2)
```
- `10 + 20 / 2` gives `20.0` (wrong!) because `/` runs before `+`.
- `(10 + 20) / 2` gives `15.0` (right!).

---

## Part 5: Quick Check Quiz

1. What is the difference between `10 / 4` and `10 // 4`?
2. What does `17 % 4` evaluate to?
3. What type does `8 / 2` return in Python?
4. What does `2 + 3 * 5` evaluate to, and why?
5. Why should you never use `^` for exponents in Python?

<details>
<summary><strong>Click to reveal answers</strong></summary>

1. `10 / 4` gives `2.5` (exact `float`). `10 // 4` gives `2` (whole-number floor division).
2. `1` (since `4 * 4 = 16`, leaving a remainder of `1`).
3. `float` (`4.0`). Regular division `/` always returns a `float`.
4. `17`, because multiplication (`3 * 5 = 15`) happens before addition (`2 + 15 = 17`).
5. `^` does NOT raise a number to a power in Python (it is bitwise XOR and silently gives the wrong answer like `2 ^ 3 == 1`). Use `**` instead.

</details>

### Mini Extension Challenge

In a copy of `solution_04.py`, also compute the **monthly cost** (assume `30` days at `250` runs/day) and print `round(monthly_cost, 2)`.

---

## Run Commands

Run these from the repository root (`learn-python-with-agentic-ai-/`):

```bash
python3 module_01_getting_started/lessons/lesson_04_numbers_and_arithmetic/example_04.py
python3 module_01_getting_started/lessons/lesson_04_numbers_and_arithmetic/exercise_04.py
python3 module_01_getting_started/lessons/lesson_04_numbers_and_arithmetic/solution_04.py
```
