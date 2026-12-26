# Lesson 05: User Input & Type Casting

- **Lesson Goal:** Read text from the user with `input()` (and remember it is **always** a `str`), then convert values between types using `int()`, `float()`, `str()`, and `bool()`.
- **Estimated Time:** 25–30 minutes
- **Prerequisites:** Lessons 01–04 (`print()`, variables, core types, `type()`, arithmetic, `round()`)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Snippet |
| :--- | :--- | :--- | :--- |
| **`input(prompt)`** | Displays a question, pauses the program, waits for the user to type and press Enter, and **always returns a `str`**. | Handing someone a paper form and waiting for them to write on it. | `name = input("Agent name: ")` |
| **Prompt string** | The message shown to the user inside `input("...")` so they know what to type. | The question printed beside a blank box. | `input("Enter count: ")` |
| **Type casting (conversion)** | Explicitly converting a value from one data type into another. | Exchanging paper money for coins of equal value. | `int("800")` → `800` |
| **`int(value)`** | Converts a whole-number string (or `float`) into an `int`. | Reading `"800"` and treating it as the number `800`. | `int("800")` → `800` |
| **`float(value)`** | Converts a number string (or `int`) into a `float`. | Reading `"0.004"` and treating it as a decimal number. | `float("0.004")` → `0.004` |
| **`str(value)`** | Converts almost any value into text (`str`). | Writing the number `200` on a label sticker `"200"`. | `str(200)` → `"200"` |
| **`bool(value)`** | Converts a value into `True` or `False`: empty/`0`/`None` → `False`; almost everything else → `True`. | Checking "is this box non-empty?" | `bool(0)` → `False` |
| **Piped input (`printf ... \|`)** | Terminal shortcut that feeds answers straight into `input()` automatically for quick testing. | Feeding pre-written answers into a quiz machine. | `printf "Bot\n800\n" \| python3 app.py` |

---

## Part 1: Core Python — Step by Step

### Step 1: `input()` ALWAYS returns a `str`

Even if the user types `800`, `input()` hands your program the **text** `"800"`, never the number `800`!

```python
raw_chars = input("Enter prompt characters: ")
print("You typed:", raw_chars)
print("Type:", type(raw_chars))
```

**Sample run (typing `800`):**
```text
Enter prompt characters: 800
You typed: 800
Type: <class 'str'>
```

**What happened:**
- Notice `<class 'str'>`!
- If you try to compute `raw_chars // 4` right now, Python will crash with a `TypeError` because you cannot divide text by `4`.

### Step 2: Converting to numbers with `int()` and `float()`

```python
chars = int("800")
rate = float("0.004")
print("chars:", chars, type(chars))
print("rate:", rate, type(rate))
print("tokens:", chars // 4)
print("cost:", (chars // 4) / 1000 * rate)
```

**Exact output:**
```text
chars: 800 <class 'int'>
rate: 0.004 <class 'float'>
tokens: 200
cost: 0.0008
```

**What happened:**
- `int("800")` turns `"800"` into whole number `800`.
- `float("0.004")` turns `"0.004"` into decimal number `0.004`.
- Now arithmetic (`//`, `/`, `*`) works smoothly!

> **Tip:** You can also combine `input()` and casting in one line, like `prompt_chars = int(input("Chars: "))`. Keeping them as two separate lines first (`raw_chars = ...` then `prompt_chars = int(raw_chars)`) makes debugging much easier for beginners.

### Step 3: Converting back to text with `str()`

Use `str()` whenever you want to glue a number onto text with `+`, or confirm a value is stored as text:

```python
tokens = 200
tokens_text = str(tokens)
print("Label: " + tokens_text)
print("Type:", type(tokens_text))
```

**Exact output:**
```text
Label: 200
Type: <class 'str'>
```

**What happened:**
- Remember Lesson 03's error: `"Label: " + 200` crashes with `TypeError`.
- Casting with `str(200)` makes both sides strings (`"Label: " + "200"`), so it works!

### Step 4: Converting with `bool()` — and the #1 beginner trap!

`bool()` answers one simple question: **"Is this value empty / zero / `None`?"**

```python
print("bool(''):", bool(""))
print("bool('SupportBot'):", bool("SupportBot"))
print("bool(0):", bool(0))
print("bool(200):", bool(200))
print("bool(None):", bool(None))
print("TRAP bool('False'):", bool("False"))
```

**Exact output:**
```text
bool(''): False
bool('SupportBot'): True
bool(0): False
bool(200): True
bool(None): False
TRAP bool('False'): True
```

**What happened:**
- `""` (empty string), `0`, `0.0`, and `None` become `False`.
- **TRAP:** `bool("False")` is **`True`**! Why? Because `"False"` is a **non-empty string** with 5 characters! Never pass user-typed `"False"` straight into `bool()`. (In Module 03 you will learn how to compare text properly with `==`.)

---

## Part 2: Agentic AI Connection

Interactive CLI tools are how developers prototype and test AI agents before wiring up a web app or chat interface:
- The user types an **agent name** (`str`).
- The user types a **prompt size** (`input()` → `int()`).
- The user types a **model price rate** (`input()` → `float()`).
- The program checks whether the name or token count is non-empty (`bool()`).
- The program estimates tokens and USD cost **before** spending a single penny on a live API call!

You are now ready to build Module 01's mini-project: [`project_agent_cost_calculator/`](../../project_agent_cost_calculator/README.md).

---

## Part 3: Line-by-Line Walkthrough of `example_05.py`

Open [`example_05.py`](example_05.py) and trace what happens with inputs `SupportBot`, `800`, and `0.004`.

- **Line 10:** Prints the header `=== INTERACTIVE TOKEN COST ESTIMATOR ===`.
- **Lines 12–15 (Collect 3 inputs):**
  - `agent_name` → `"SupportBot"` (`str`)
  - `raw_chars` → `"800"` (`str` — NOT `int` yet!)
  - `raw_rate` → `"0.004"` (`str` — NOT `float` yet!)
- **Lines 17–20 (Prove `input()` returns `str`):** Prints `<class 'str'>` for both `raw_chars` and `raw_rate`.
- **Lines 22–24 (Cast to numbers):**
  - `prompt_chars = int(raw_chars)` → `800` (`int`)
  - `rate_per_1k = float(raw_rate)` → `0.004` (`float`)
- **Lines 26–28 (Math):**
  - `estimated_tokens = 800 // 4` → `200`
  - `estimated_cost = (200 / 1000) * 0.004` → `0.0008`
- **Lines 30–31:** `tokens_as_text = str(200)` → `"200"` (`str`).
- **Lines 33–35:**
  - `has_agent_name = bool("SupportBot")` → `True`
  - `has_tokens = bool(200)` → `True`
- **Lines 37–43 (Summary):** Prints all results cleanly, rounding cost to 6 decimal places.

**Exact output when piping `printf "SupportBot\n800\n0.004\n" | python3 ...`:**
```text
=== INTERACTIVE TOKEN COST ESTIMATOR ===
Enter agent name: Enter prompt character count: Enter rate per 1,000 tokens (USD): 
Type of raw_chars: <class 'str'>
Type of raw_rate: <class 'str'>

=== ESTIMATE SUMMARY ===
Agent: SupportBot | has name?: True
Estimated tokens: 200 | as str type: <class 'str'>
Has tokens?: True
Rate per 1k tokens: 0.004
Estimated cost (USD): 0.0008
```
*(When you run it interactively and press Enter yourself, each answer appears right after its prompt on its own line!)*

---

## Part 4: Common Errors & How to Fix Them

### 1. Doing math directly on `input()` without casting
```python
print("100" // 4)
```
**Verbatim Python error:**
```text
TypeError: unsupported operand type(s) for //: 'str' and 'int'
```
- **Why it happened:** `input()` returns `"100"` (`str`), and you cannot floor-divide text.
- **Fix:** Cast first: `int("100") // 4` → `25`.

### 2. Calling `int()` on letters
```python
print(int("hello"))
```
**Verbatim Python error:**
```text
ValueError: invalid literal for int() with base 10: 'hello'
```
- **Why it happened:** `"hello"` is not a valid whole number.
- **Fix:** Only pass digit text (like `"800"`) into `int()`. (In Module 07 you will learn `try`/`except` to handle bad user input gracefully.)

### 3. Calling `int()` directly on a decimal string
```python
print(int("0.5"))
```
**Verbatim Python error:**
```text
ValueError: invalid literal for int() with base 10: '0.5'
```
- **Why it happened:** `int()` refuses strings containing a decimal point `.`!
- **Fix:** Use `float("0.5")` if you want `0.5`, or `int(float("0.5"))` if you truly want to drop the decimal and get `0`.

### 4. Including a `$` sign or commas in a number string
```python
print(float("$0.05"))
```
**Verbatim Python error:**
```text
ValueError: could not convert string to float: '$0.05'
```
- **Why it happened:** `float()` only accepts plain digits, an optional sign (`-`), and a decimal point (`.`) — no `$` or `,`.
- **Fix:** Ask users to enter plain numbers like `0.05` (no currency symbol).

---

## Part 5: Quick Check Quiz

1. What data type does `input("Enter a number: ")` return if the user types `42`?
2. Which function converts `"0.0025"` into a usable decimal number?
3. What happens if you run `int("3.9")`?
4. What does `bool("False")` return, and why?
5. What does `bool(0)` return?

<details>
<summary><strong>Click to reveal answers</strong></summary>

1. `str` (`"42"`) — `input()` **always** returns a string.
2. `float("0.0025")`.
3. `ValueError: invalid literal for int() with base 10: '3.9'` — `int()` cannot parse a decimal point inside a string directly.
4. `True`, because `"False"` is a non-empty string (it has 5 characters).
5. `False`.

</details>

### Mini Extension Challenge

In a copy of `solution_05.py`, also ask the user for `planned_runs = int(input("Planned runs: "))`, compute `total_batch_cost = estimated_cost * planned_runs`, and print the rounded batch cost to 4 decimal places.

---

## Run Commands

Run these from the repository root (`learn-python-with-agentic-ai-/`):

```bash
python3 module_01_getting_started/lessons/lesson_05_user_input_and_type_casting/example_05.py
python3 module_01_getting_started/lessons/lesson_05_user_input_and_type_casting/exercise_05.py
python3 module_01_getting_started/lessons/lesson_05_user_input_and_type_casting/solution_05.py
```

Or test quickly with piped inputs:

```bash
printf "SupportBot\n800\n0.004\n" | python3 module_01_getting_started/lessons/lesson_05_user_input_and_type_casting/example_05.py
```
