# Lesson 38: Reading Tracebacks & Debugging

**Lesson Goal:** Read Python tracebacks calmly from bottom to top, diagnose the 8 classic Python errors, and apply a repeatable debugging checklist to broken agent tool calls and loops.  
**Estimated Time:** 25–30 minutes  
**Prerequisites:** Modules 01–07 (`json`, dicts, lists, loops, functions, `pathlib.Path`, `try`/`except`/`raise`)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **Traceback (stack trace)** | Python's call-by-call receipt showing where an error occurred. | A delivery slip read backward from doorstep to warehouse. | `traceback.format_exc()` |
| **Frame** | One function call currently active when the crash happened. | One floor in a stack of offices forwarding a memo. | `File "...", line 12, in parse_tool_payload` |
| `SyntaxError` | Python could not parse your code before running line 1. | A sentence with missing punctuation the reader rejects. | `if True print("hi")` |
| `IndentationError` | Wrong or missing leading spaces in a code block. | An outline whose sub-bullets are not pushed right. | `if True:\nprint("hi")` |
| `NameError` | Using a variable or function name Python does not know yet. | Asking a coworker for a folder that was never labeled. | `print(unknown_variable)` |
| `TypeError` | Passing the wrong data type to an operator or function. | Trying to plug a USB cable into an HDMI port. | `"step " + 1` |
| `ValueError` | Right data type, invalid content/value for the operation. | Handing a bank a check written for `"five"` instead of `5`. | `int("five")` |
| `KeyError` | Asking a `dict` for a key that is not inside it. | Opening a filing drawer with a label that does not exist. | `{"tool": "read"}["path"]` |
| `IndexError` | Asking a list/string for a position beyond its length. | Reaching for item #6 in a 2-item shopping list. | `["a", "b"][5]` |
| `AttributeError` | Calling a method or attribute an object does not have (often `None`). | Asking an empty chair to answer the phone. | `None.strip()` |
| `repr(x)` / `{x!r}` | Shows the unambiguous debug form of `x` (quotes, `\n`, `\t`). | Turning on a blacklight to spot invisible ink. | `print(f"{raw_arg!r}")` |
| `assert` | Stops immediately with `AssertionError` if an assumption is `False`. | A smoke alarm that fires the instant a rule is broken. | `assert max_steps > 0` |
| **Binary search debugging** | Cut the search space in half each step to isolate the first bug. | Guessing a number 1–100 by always checking the middle. | `mid = (low + high) // 2` |

---

## Part 1: Core Python — Step by Step

### 1.1 Always Read Tracebacks Bottom-to-Top

A traceback looks intimidating only if you read it from the top. Read it in **three reverse steps**:

1. **Bottom line:** *What* broke (`KeyError: 'path'`).
2. **Frame right above:** *Where* the crash happened (`parse_tool_payload`, line 12).
3. **Frames above that:** *Who called it* (`run_tool_step`, line 17 -> `<module>`, line 23).

In Python 3.11+, caret markers (`~~~~^^^^`) even underline the exact sub-expression that failed:

```text
  File ".../example_38.py", line 12, in parse_tool_payload
    return data["args"]["path"]
           ~~~~~~~~~~~~^^^^^^^^
KeyError: 'path'
```

`data["args"]` succeeded (`~~~~`), and `["path"]` raised `KeyError` (`^^^^^^^^`).

### 1.2 The 8 Classic Python Errors at a Glance

| # | Error | When It Happens | Fastest Fix |
| :---: | :--- | :--- | :--- |
| 1 | `SyntaxError` | Before run (parse time) | Check missing `:`, quotes, commas, or closing `)`/`}`/`]`. |
| 2 | `IndentationError` | Before run (parse time) | Use consistent **4 spaces** per block; never mix tabs and spaces. |
| 3 | `NameError` | Runtime | Check spelling, scope, and that the variable is defined *before* use. |
| 4 | `TypeError` | Runtime | Inspect types with `type(x)`; convert or stop mixing `None`/`int`/`str`. |
| 5 | `ValueError` | Runtime | Validate string/JSON format before `int()`, `float()`, or unpacking. |
| 6 | `KeyError` | Runtime | Print `data.keys()`; use `.get(key)` when optional. |
| 7 | `IndexError` | Runtime | Check `len(items)` before indexing; prefer `for item in items:`. |
| 8 | `AttributeError` | Runtime | Often means a function returned `None`; check `if x is not None:`. |

### 1.3 The Systematic Debugging Checklist

Instead of guessing randomly, run this 4-step checklist:

1. **Expose hidden state with `repr()`:**
```python
raw_arg = "  app.log\n"
print(f"Plain print : {raw_arg}")
print(f"repr() view : {raw_arg!r}")
```
Output:
```text
Plain print :   app.log

repr() view : '  app.log\n'
```
2. **Guard assumptions with `assert`:**
```python
max_steps = 4
assert max_steps > 0, f"max_steps must be positive, got {max_steps}"
```
3. **Isolate the first bad step with binary search:**
   When step 1 works and step 8 fails, check step 4 (the midpoint). Each check eliminates half the timeline in `O(log n)` checks!
4. **Fix one thing and re-run:** Keep notes of what changed so you know what actually fixed the bug.

---

## Part 2: Agentic AI Connection

AI agents fail in two classic ways where systematic debugging saves hours:

1. **Malformed LLM tool JSON:** Language models sometimes wrap JSON in trailing commas, return `"file"` instead of `"path"`, or leave stray whitespace/newlines inside paths. Printing `repr(raw_payload)` and validating keys before indexing stops silent crashes and gives the model a clear error observation to self-correct.
2. **Runaway loops:** A confused agent can call the exact same tool with the same query over and over until `max_steps` or API budget runs out. Checking consecutive history entries spots repeats immediately:

```python
action_history = ["read_log", "search_docs", "search_docs", "search_docs"]
for index in range(1, len(action_history)):
    if action_history[index] == action_history[index - 1]:
        print(f"ALERT: Runaway repeat at step {index + 1} -> {action_history[index]!r} repeated twice in a row!")
        break
```
Output:
```text
ALERT: Runaway repeat at step 3 -> 'search_docs' repeated twice in a row!
```

---

## Part 3: Line-by-Line Walkthrough of `example_38.py`

1. **`parse_tool_payload(raw_json)` & `run_tool_step(raw_json)`:** Creates a real 2-function call stack so Python emits a multi-frame traceback when `"path"` is missing from `data["args"]`.
2. **Section 1 (`traceback.format_exc()`):** Catches the `KeyError` so the demo finishes running, prints the full formatted traceback, and summarizes bottom-to-top reading.
3. **Section 2 (`error_demos`):** Stores 6 small broken lambdas (`NameError`, `TypeError`, `ValueError`, `KeyError`, `IndexError`, `AttributeError`), runs each inside `try`/`except`, and prints the exact exception type and message. (`SyntaxError` and `IndentationError` cannot run inside `try` in the same file because Python parses the whole script first!)
4. **Section 3 (Toolkit):** Shows `repr()` exposing `"  app.log\n"`, verifies `max_steps > 0` with `assert`, and binary-searches an 8-step timeline (`True, True, True, True, False, False, False, False`) to pinpoint step 5 in just 3 checks.
5. **Section 4 (Runaway Loop Check):** Compares adjacent entries in `action_history` and flags the repeated `'search_docs'` call at step 3.

### Exact Output of `example_38.py`

```text
=== 1. Multi-Frame Traceback (Read Bottom-to-Top) ===
Traceback (most recent call last):
  File "/home/antigravity/gurmeetsingh-vibelab/learn-python-with-agentic-ai-/module_08_debugging_logging_and_tests/lessons/lesson_38_reading_tracebacks_and_debugging/example_38.py", line 23, in <module>
    run_tool_step(bad_payload)
  File "/home/antigravity/gurmeetsingh-vibelab/learn-python-with-agentic-ai-/module_08_debugging_logging_and_tests/lessons/lesson_38_reading_tracebacks_and_debugging/example_38.py", line 17, in run_tool_step
    return parse_tool_payload(raw_json)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/antigravity/gurmeetsingh-vibelab/learn-python-with-agentic-ai-/module_08_debugging_logging_and_tests/lessons/lesson_38_reading_tracebacks_and_debugging/example_38.py", line 12, in parse_tool_payload
    return data["args"]["path"]
           ~~~~~~~~~~~~^^^^^^^^
KeyError: 'path'
-> Bottom line tells you WHAT broke: KeyError: 'path'
-> Frame above it tells you WHERE it broke: parse_tool_payload()
-> Frame above that shows WHO called it: run_tool_step()

=== 2. Classic Runtime Errors Caught & Diagnosed ===
  NameError      | NameError: name 'unknown_variable' is not defined
  TypeError      | TypeError: can only concatenate str (not "int") to str
  ValueError     | ValueError: invalid literal for int() with base 10: 'five'
  KeyError       | KeyError: 'args'
  IndexError     | IndexError: list index out of range
  AttributeError | AttributeError: 'NoneType' object has no attribute 'strip'

=== 3. Systematic Debugging Toolkit ===
Plain print :   app.log

repr() view : '  app.log\n'
assert ok   : max_steps=4
  binary search checking index 3 (step 4, ok=True)
  binary search checking index 5 (step 6, ok=False)
  binary search checking index 4 (step 5, ok=False)
First failing step found: step 5

=== 4. Detecting a Runaway Agent Loop ===
ALERT: Runaway repeat at step 3 -> 'search_docs' repeated twice in a row!
```

---

## Part 4: Common Errors & Fixes (Verbatim Python 3.12 Output)

### 1. Missing colon -> `SyntaxError`
```text
  File "<string>", line 1
    if True print("hi")
            ^^^^^
SyntaxError: invalid syntax
```
**Fix:** Add `:` after the condition (`if True: print("hi")`).

### 2. Missing indentation -> `IndentationError`
```text
  File "<string>", line 2
    print("hi")
    ^^^^^
IndentationError: expected an indented block after 'if' statement on line 1
```
**Fix:** Indent lines inside `if`, `for`, `def`, and `try` blocks by **4 spaces**.

### 3. Missing dictionary key -> `KeyError`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
KeyError: 'path'
```
**Fix:** Inspect `d.keys()` or use `d.get("path")` when a key might be omitted.

### 4. Trailing comma in LLM JSON -> `json.decoder.JSONDecodeError`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/json/__init__.py", line 346, in loads
    return _default_decoder.decode(s)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/json/decoder.py", line 338, in decode
    obj, end = self.raw_decode(s, idx=_w(s, 0).end())
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/json/decoder.py", line 354, in raw_decode
    obj, end = self.scan_once(s, idx)
               ^^^^^^^^^^^^^^^^^^^^^^
json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 17 (char 16)
```
**Fix:** Remove the trailing comma (`{"tool": "read"}`); note `JSONDecodeError` is a subclass of `ValueError`.

### 5. Failed invariant -> `AssertionError`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
AssertionError: max_steps must be positive
```
**Fix:** Validate configuration early (or raise `ValueError` for user-supplied inputs so it cannot be disabled with `python -O`).

---

## Part 5: Quick Check Quiz

1. When a Python traceback has 5 frames, which line should you read **first**?
2. Which two classic errors happen *before* Python executes line 1?
3. What does `AttributeError: 'NoneType' object has no attribute 'strip'` usually tell you?
4. Why is `print(repr(x))` better than `print(x)` when debugging filenames or LLM strings?
5. If an agent pipeline has 16 ordered steps and fails somewhere in the middle, how many checks does binary search need at most?

<details>
<summary><b>Click to reveal answers</b></summary>

1. The **bottom line** — it tells you the exact exception type and message (what broke).
2. `SyntaxError` and `IndentationError`.
3. The variable holding `x` is actually `None` (often because a function forgot to `return` or returned `None` on a missing key).
4. `repr(x)` reveals quotes, leading/trailing spaces, `\n`, `\t`, and exact data types that normal `print()` hides.
5. At most 4 checks ($\log_2(16) = 4$), because each midpoint check cuts the remaining steps in half.

</details>

### Mini Extension Challenge
Update `find_repeated_action_step` in `exercise_38.py` into a version that takes `repeat_threshold=3` so an agent is allowed to retry a tool twice, and only alerts when the exact same action runs `3` times in a row.

---

## Run Commands

```bash
python3 module_08_debugging_logging_and_tests/lessons/lesson_38_reading_tracebacks_and_debugging/example_38.py
python3 module_08_debugging_logging_and_tests/lessons/lesson_38_reading_tracebacks_and_debugging/exercise_38.py
python3 module_08_debugging_logging_and_tests/lessons/lesson_38_reading_tracebacks_and_debugging/solution_38.py
```
