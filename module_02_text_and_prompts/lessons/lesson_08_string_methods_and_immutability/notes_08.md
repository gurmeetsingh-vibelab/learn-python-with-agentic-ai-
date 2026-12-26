# Lesson 08: String Methods and Immutability

- **Lesson Goal:** Clean, normalize, and inspect messy text using built-in string methods and left-to-right method chaining, while understanding why strings are **immutable**.
- **Estimated Time:** 25 minutes
- **Prerequisites:** Lesson 07 (`lesson_07_joining_and_repeating_strings`)

> **Zero-Forward-Reference Note:** Every code snippet here uses only concepts from Lessons 01–08 (no f-strings, no indexing/slicing, and no `if`/`for`/`def`).

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Snippet |
| :--- | :--- | :--- | :--- |
| **Immutability** | A string cannot be edited in place; methods return a brand-new string | Writing on a printed page — edits need a fresh copy | `clean = raw.lower()` |
| **Method (`.name()`)** | An action attached to a value, called with a dot and `()` | Pressing a button on an appliance | `"HI".lower()` |
| **`.strip()`** | Removes spaces, tabs, and `\n` from both ends | Trimming blank margins off a photo | `"  hi\n".strip()` |
| **`.lstrip()` / `.rstrip()`** | Removes whitespace only from the left / right end | Trimming only one edge of a photo | `"  hi  ".rstrip()` |
| **`.lower()` / `.upper()`** | Converts all letters to lowercase / UPPERCASE | Toggling Caps Lock off / on | `"Error".lower()` |
| **`.title()`** | Capitalizes the first letter of each word | Formatting a headline or person's name | `"tier one".title()` |
| **`.replace(old, new)`** | Swaps every match of `old` with `new` | Find-and-replace in a document editor | `"a!!".replace("!!", ".")` |
| **`.startswith(prefix)`** | Returns `True` if text begins with `prefix` | Checking the label at the top of a folder | `"URGENT: x".startswith("URGENT")` |
| **`.endswith(suffix)`** | Returns `True` if text ends with `suffix` | Checking a file's ending like `.log` | `"ok.".endswith(".")` |
| **`.count(sub)`** | Counts how many times `sub` appears | Tallying every mention of a keyword | `"err err".count("err")` |
| **Method chaining** | Calling several methods in a row, flowing left-to-right | An assembly line of cleanup stations | `s.strip().lower()` |

---

## Part 1: Core Python — Step by Step

### 1. Strings Are Immutable
Calling a method on a string **never** modifies the original variable. If you forget to save the result with `=`, the cleaned copy is thrown away!

```python
raw = "  HELLO  "
raw.lower()
print("Still original:", raw)

clean = raw.strip().lower()
print("Saved copy:", clean)
```

Output:
```text
Still original:   HELLO  
Saved copy: hello
```

### 2. Trimming Whitespace with `.strip()`, `.lstrip()`, `.rstrip()`
Notice that `.strip()` removes whitespace only from the **outer edges**, never spaces inside the middle of a sentence.

```python
text = "   hi agent   \n"
print("lstrip len:", len(text.lstrip()))
print("rstrip len:", len(text.rstrip()))
print("strip:", text.strip())
```

Output:
```text
lstrip len: 12
rstrip len: 11
strip: hi agent
```

### 3. Case Normalization: `.lower()`, `.upper()`, `.title()`
Case methods help standardize emails, badges, and agent names.

```python
print("Alice.PATEL@Example.COM".lower())
print("critical".upper())
print("billing support agent".title())
```

Output:
```text
alice.patel@example.com
CRITICAL
Billing Support Agent
```

### 4. `.replace()` and Method Chaining Left-to-Right
Each method produces a new string that immediately becomes the input to the **next** method on its right.

```python
raw_note = "  URGENT!! fix error  "
clean_note = raw_note.strip().lower().replace("!!", ":")
print(clean_note)
```

Output:
```text
urgent: fix error
```

Order matters! If you called `.replace("URGENT", "HIGH")` **after** `.lower()`, it would not match because the text was already lowercased to `"urgent"`.

### 5. Inspecting Text: `.startswith()`, `.endswith()`, `.count()`
These three methods do not return modified text — they return `True`/`False` (`bool`) or a count (`int`).

```python
ticket = "error: login timeout. error 503."
print("Starts with error:", ticket.startswith("error"))
print("Ends with period:", ticket.endswith("."))
print("Count of error:", ticket.count("error"))
```

Output:
```text
Starts with error: True
Ends with period: True
Count of error: 2
```

---

## Part 2: Agentic AI Connection

Real customer emails and support tickets are messy: extra spaces, trailing `\n` newlines, inconsistent `ALL CAPS`, double exclamation marks, and mixed-case email addresses.

Before an agent routes a ticket, checks keywords, or saves metadata, a **normalization pipeline** runs using chained string methods:
- `.strip().lower()` prevents `"Error"`, `"ERROR"`, and `"error "` from being treated as three different words.
- `.replace()` cleans noisy punctuation or redacts placeholder secrets before sending text to a model.
- `.startswith()` / `.endswith()` let later modules detect command prefixes like `"[priority]"` or file extensions like `".log"`.
- `.count("error")` gives a quick signal of how noisy or urgent a ticket is.

All of this happens safely without mutating the original `raw_ticket` audit record (thanks to immutability!).

---

## Part 3: Line-by-Line Walkthrough of `example_08.py`

- **Lines 4–5:** Defines two messy real-world inputs: `raw_email` (extra spaces on both ends plus `\n`) and `raw_ticket` (outer spaces, `URGENT:`, `!!`, and mixed-case `error`/`ERROR`).
- **Lines 8–9:** Calls `raw_email.lower()` without assigning it, proving immutability — printing `raw_email` shows the original spaces, uppercase letters, and trailing newline are untouched.
- **Lines 12–17:** Compares `.lstrip()` (length 27 — removed 3 leading spaces), `.rstrip()` (length 26 — removed 3 trailing spaces + `\n`), and `.strip().lower()` (`"alice.patel@example.com"`).
- **Lines 20–23:** Formats `"tier one helper".title()` to `"Tier One Helper"` and `"open".upper()` to `"OPEN"`.
- **Lines 26–33:** Uses parentheses so the method chain reads cleanly step-by-step:
  1. `.strip()` trims outer spaces
  2. `.lower()` converts everything to lowercase
  3. `.replace("!!", ".")` softens `"!!"` to `"."`
  4. `.replace("urgent:", "[priority]")` turns the prefix into a clean tag
- **Lines 36–42:** Inspects `clean_ticket` with `.startswith("[priority]")` (`True`), `.endswith(".")` (`True`), and `.count("error")` (`2`).

---

## Part 4: Common Errors & How to Fix Them

### 1. Forgetting parentheses `()` after a method name
```python
x = "  hi  ".strip
print(x)
```
Actual Python 3.12 output:
```text
<built-in method strip of str object at 0x7ff31dfebfc0>
```
**Why & Fix:** Without `()`, Python gives you the method itself instead of running it. Add parentheses: `"  hi  ".strip()`.

### 2. Misspelling a method name
```python
"hello".lowr()
```
Verbatim Python 3.12 error:
```text
AttributeError: 'str' object has no attribute 'lowr'. Did you mean: 'lower'?
```
**Why & Fix:** Python 3.12 even suggests the right name! Fix the spelling to `.lower()`.

### 3. Trying to overwrite part of a string in place
```python
s = "agent"
s[0] = "A"
```
Verbatim Python 3.12 error:
```text
TypeError: 'str' object does not support item assignment
```
**Why & Fix:** Strings are immutable (you will learn `[0]` indexing in Lesson 10). Always create a new string using methods like `.title()` or `.replace()`.

### 4. Calling a string method on an integer
```python
code = 503
code.strip()
```
Verbatim Python 3.12 error:
```text
AttributeError: 'int' object has no attribute 'strip'
```
**Why & Fix:** Only `str` objects have `.strip()`. Convert first with `str(code)` if you actually need text cleanup.

---

## Part 5: Quick Check Quiz

1. If `name = "  Ada  "` and you run `name.strip()` without `=`, what is `name` afterward?
2. What does `"  LOG  ".lstrip()` keep that `.strip()` removes?
3. What is the result of `"AbC".lower().replace("A", "X")`? Why?
4. What data type do `.startswith()` and `.endswith()` return?
5. What data type does `.count()` return?

### Answers
1. Still `"  Ada  "` — strings are immutable unless you reassign (`name = name.strip()`).
2. The trailing spaces on the right side.
3. `"abc"` — `.lower()` runs first, turning `"A"` into `"a"`, so `.replace("A", "X")` finds no uppercase `"A"` to replace!
4. `bool` (`True` or `False`).
5. `int`.

### Mini Extension Challenge
In `solution_08.py`, chain one more `.replace("invoice", "[billing-doc]")` call onto `clean_body` and add a check printing `clean_body.count("billing")`.

---

## Run Commands

```bash
python3 module_02_text_and_prompts/lessons/lesson_08_string_methods_and_immutability/example_08.py
python3 module_02_text_and_prompts/lessons/lesson_08_string_methods_and_immutability/exercise_08.py
python3 module_02_text_and_prompts/lessons/lesson_08_string_methods_and_immutability/solution_08.py
```
