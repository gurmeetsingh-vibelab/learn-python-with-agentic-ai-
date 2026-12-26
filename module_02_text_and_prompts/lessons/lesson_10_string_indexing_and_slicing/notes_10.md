# Lesson 10: String Indexing and Slicing

- **Lesson Goal:** Pick single characters with `[index]`, extract substrings with `[start:stop:step]`, locate markers with `.find()`, and safely truncate oversized prompts to a character budget.
- **Estimated Time:** 25 minutes
- **Prerequisites:** Lesson 09 (`lesson_09_f_strings_and_formatting`)

> **Zero-Forward-Reference Note:** Every code snippet here uses only concepts from Lessons 01–10 (no `if`/`for`/`def`, no lists/dicts, no `try`/`except`).

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Snippet |
| :--- | :--- | :--- | :--- |
| **Index (`[i]`)** | Position number of a single character in a string | Apartment numbers along a hallway | `ch = "BOT"[0]` |
| **Zero-based indexing** | Counting starts at `0`, not `1` | Ground floor = `0`, first floor = `1` | `"AGENT"[0]  # 'A'` |
| **Negative indexing (`[-1]`)** | Counts backward from the end (`-1` is the last char) | Stepping back from the finish line | `"AGENT"[-1]  # 'T'` |
| **Slicing (`[start:stop]`)** | Extracts characters from `start` up to (NOT including) `stop` | Cutting a strip of tape at two marks | `"TKT-2048"[:3]  # 'TKT'` |
| **Omitted bounds (`[:N]`, `[N:]`)** | Blank `start` means beginning; blank `stop` means end | "From the start to N" or "from N onward" | `"ABCDEF"[3:]  # 'DEF'` |
| **Step (`[::step]`)** | Skips characters by `step` (`-1` walks backward) | Reading every second letter or backwards | `"A1B2"[::2]  # 'AB'` |
| **`.find(sub)`** | Returns the starting index of `sub`, or `-1` if missing | Scanning a page for a bookmark | `"hi: ok".find(":")` |
| **Truncation** | Cutting text down to a safe maximum length | Fitting a headline inside a small banner | `msg[:60] + "..."` |
| **Character budget** | Maximum characters allowed in a prompt or preview | Packing a suitcase with a weight limit | `max_chars = 60` |

---

## Part 1: Core Python — Step by Step

### 1. Positive (`[0]`) and Negative (`[-1]`) Indexing
Every character has two addresses: a forward index starting at `0`, and a backward index starting at `-1`:

```text
String :   A    G    E    N    T
Pos    :   0    1    2    3    4
Neg    :  -5   -4   -3   -2   -1
```

```python
word = "AGENT"
print(f"First: {word[0]}, Third: {word[2]}, Last: {word[-1]}")
```

Output:
```text
First: A, Third: E, Last: T
```

### 2. Slicing `[start:stop]` and Omitted Bounds
Remember the **half-open rule**: Python **includes** `start` and **stops just before** `stop`.

```python
ticket = "TKT-2048"
print(ticket[0:3])   # chars at 0, 1, 2
print(ticket[:3])    # omitted start -> from index 0
print(ticket[4:])    # omitted stop -> to the very end
```

Output:
```text
TKT
TKT
2048
```

Bonus: slicing **never crashes** with `IndexError` if `stop` is bigger than the string length! `"hi"[:50]` safely returns `"hi"`.

### 3. Finding a Marker with `.find()`
When you don't know the exact character position of a separator like `"|"`, let `.find()` find it for you. If the marker is missing, `.find()` returns `-1` instead of crashing.

```python
header = "TKT-2048 | Billing help"
bar = header.find("|")
print(f"'|' at {bar} -> {header[bar + 2:]}")
print(f"'XYZ' at {header.find('XYZ')}")
```

Output:
```text
'|' at 9 -> Billing help
'XYZ' at -1
```

### 4. Step Slicing `[::2]` and Reversing `[::-1]`
Add a second colon for the step size:

```python
code = "A1B2C3D4"
print(code[::2])    # every 2nd character
print(code[::-1])   # negative step reverses the string
```

Output:
```text
ABCD
4D3C2B1A
```

---

## Part 2: Agentic AI Connection

Users sometimes paste huge stack traces, emails, or logs into a support chat. Sending 50,000 raw characters to an LLM wastes tokens, spikes latency, and can blow past a prompt's **context window**.

Slicing (`message[:max_chars]`) gives agents a simple, crash-free way to enforce a **character budget** — even if the message is shorter than `max_chars`!

```python
user_msg = "Our gateway has been throwing HTTP 503 errors for twenty minutes straight."
max_chars = 40
preview = user_msg[:max_chars] + "..."
print(f"Original: {len(user_msg)} chars -> Preview: {len(preview)} chars")
print(preview)
```

Output:
```text
Original: 74 chars -> Preview: 43 chars
Our gateway has been throwing HTTP 503 e...
```

(In Module 03, once you learn `if`, you will only add `"..."` when the message actually exceeds the budget!)

And `.find()` lets agents split structured headers like `"LOG-905 | USER: ..."` reliably regardless of how long the ID prefix is.

---

## Part 3: Line-by-Line Walkthrough of `example_10.py`

- **Lines 5–9:** Stores `"TKT-2048 | Checkout error 503"` in `ticket_header`, grabs `first_char` (`'T'`) with `[0]` and `last_char` (`'3'`) with `[-1]`, and prints both using `!r`.
- **Lines 12–16:** Slices `ticket_id` (`[0:8]` -> `"TKT-2048"`), `prefix_short` (`[:3]` -> `"TKT"`), and `summary_part` (`[11:]` -> `"Checkout error 503"`).
- **Lines 19–24:** Uses `.find("|")` (returns index `9`), slices `ticket_header[bar_index + 2:]` to skip `"| "` cleanly, and checks `.find("REFUND")` (returns `-1` because it is absent).
- **Lines 27–30:** Uses step slicing on `"A1B2C3D4"`: `[::2]` picks `"ABCD"`, and `[::-1]` reverses it to `"4D3C2B1A"`.
- **Lines 33–42:** Stores a 143-character user message, sets `max_chars = 60`, creates `safe_preview = oversized_message[:max_chars] + "..."` (63 chars total), and prints the length comparison and preview.

---

## Part 4: Common Errors & How to Fix Them

### 1. Index out of range
```python
s = "BOT"
print(s[3])
```
Verbatim Python 3.12 error:
```text
IndexError: string index out of range
```
**Why & Fix:** A 3-character string has indices `0`, `1`, and `2` — there is no index `3`! Use `s[2]` or `s[-1]` for the last character.

### 2. Using a float as an index
```python
s = "BOT"
print(s[1.0])
```
Verbatim Python 3.12 error:
```text
TypeError: string indices must be integers, not 'float'
```
**Why & Fix:** Division with `/` produces a `float`. Use an integer (`int`) or floor division `//` for indices.

### 3. Trying to change a character via index assignment
```python
s = "bot"
s[0] = "B"
```
Verbatim Python 3.12 error:
```text
TypeError: 'str' object does not support item assignment
```
**Why & Fix:** Strings are immutable! Build a new string instead: `"B" + s[1:]`.

### 4. Calling `.index()` when a substring might be missing
```python
s = "hello"
print(s.index("z"))
```
Verbatim Python 3.12 error:
```text
ValueError: substring not found
```
**Why & Fix:** Prefer `.find("z")`, which safely returns `-1` instead of crashing your script.

---

## Part 5: Quick Check Quiz

1. For `s = "PROMPT"`, what are `s[0]`, `s[2:5]`, and `s[-1]`?
2. What does `"Hi"[:100]` return — a result or an `IndexError`?
3. What does `"hello".find("missing")` return?
4. How do you reverse any string `text` with slicing?
5. Why is `stop` excluded in `text[0:8]`?

### Answers
1. `s[0]` is `'P'`, `s[2:5]` is `'OMP'`, and `s[-1]` is `'T'`.
2. It safely returns `"Hi"` — slicing clamps to the string edges without crashing.
3. `-1`.
4. `text[::-1]`.
5. Python uses half-open intervals `[start:stop)` so the length of the slice is always `stop - start` (`8 - 0 = 8` characters).

### Mini Extension Challenge
In `solution_10.py`, slice the exact numeric ID `"905"` out of `record` by finding `"-"` and `" |"` with `.find()`, and print it with an f-string!

---

## Run Commands

```bash
python3 module_02_text_and_prompts/lessons/lesson_10_string_indexing_and_slicing/example_10.py
python3 module_02_text_and_prompts/lessons/lesson_10_string_indexing_and_slicing/exercise_10.py
python3 module_02_text_and_prompts/lessons/lesson_10_string_indexing_and_slicing/solution_10.py
```
