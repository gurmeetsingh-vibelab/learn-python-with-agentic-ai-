# Lesson 37: Exceptions, Custom Errors & Retries

**Lesson Goal:** Catch specific failures with `try`/`except`/`else`/`finally`, raise meaningful custom errors (`class ToolError(Exception):`), and build bounded retry loops with exponential backoff so agents self-heal instead of crashing.  
**Estimated Time:** 25–30 minutes  
**Prerequisites:** Modules 01–06 + Lessons 33–36 (functions, loops, dicts, `import`, sandboxed tools)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| `try` / `except` | Runs risky code and handles a **specific** error cleanly without crashing. | A safety net under one specific trapeze stunt. | `except ValueError:` |
| `else` (with `try`) | Runs **only** if the `try` block raised no error. | Celebrating only when the landing succeeds. | `else: return {"ok": True}` |
| `finally` | Runs **always** — whether `try` succeeded or failed. | Locking the lab door on your way out either way. | `finally: cleanup()` |
| **Bare `except:`** | Catches *every* error blindly (even `KeyboardInterrupt` / typos) — **never use!** | Turning off the smoke alarm instead of fixing the fire. | *(Avoid! Name the exact error.)* |
| `raise` | Deliberately signals an error when something violates your rules. | Pulling the fire alarm on a bad request. | `raise ToolError("timeout")` |
| `class ToolError(Exception):` | Minimal 2-line custom error type so callers can distinguish tool failures from bugs. | Printing a red "TOOL ERROR" stamp instead of a generic note. | `class ToolError(Exception): pass` |
| **Exponential backoff** | Waiting longer between each retry (`d`, `2d`, `4d`, ...). | Knocking gently, then waiting a bit longer each time. | `delay = base_delay * (2 ** (attempt - 1))` |
| **Structured error observation** *(AI)* | Returning `{"ok": False, "error_type": ..., "message": ...}` to the agent loop. | Telling the assistant *why* a tool failed so it can adapt. | `return {"ok": False, "error_type": "ToolError"}` |

---

## Part 1: Core Python — Step by Step

### 1.1 `try` / `except` / `else` / `finally`
Put only the risky line(s) inside `try:`, name the exact exception in `except`, keep the success path in `else:`, and put cleanup in `finally:`:
```python
def parse_steps(text):
    try:
        steps = int(text)
    except ValueError:
        return "invalid number"
    else:
        return f"steps={steps}"
    finally:
        print("  (checked input)")

print(parse_steps("4"))
print(parse_steps("oops"))
```
Output:
```text
  (checked input)
steps=4
  (checked input)
invalid number
```
Never write bare `except:` — it silently swallows typos (`NameError`), broken logic, and even `Ctrl+C` (`KeyboardInterrupt`).

### 1.2 Minimal custom exceptions (`class ToolError(Exception):`)
Full classes and object-oriented programming arrive in **Module 09**. Right now you only need this tiny **2-line pattern** to create a named error type:
```python
class ToolError(Exception):
    """Raised when an agent tool fails in a recoverable way."""
```
Think of `(Exception)` as telling Python: *"Borrow all normal error behavior from built-in `Exception`, just give it our own clear name `ToolError`."* The docstring (or `pass`) finishes the class body!
```python
try:
    raise ToolError("503 service unavailable")
except ToolError as exc:
    print(f"Caught custom error: {exc}")
```
Output:
```text
Caught custom error: 503 service unavailable
```

### 1.3 Bounded retry loop with exponential backoff
For **transient** glitches (network blips, `503` timeouts), wait a little longer after each failure using `base_delay * (2 ** (attempt - 1))` and `time.sleep(delay)`. Never retry forever!
```python
base_delay = 0.5
for attempt in range(1, 5):
    print(f"After failure #{attempt} -> wait {base_delay * (2 ** (attempt - 1))}s")
```
Output:
```text
After failure #1 -> wait 0.5s
After failure #2 -> wait 1.0s
After failure #3 -> wait 2.0s
After failure #4 -> wait 4.0s
```

---

## Part 2: Agentic AI Connection

When a tool raises an uncaught exception inside an agent loop, the **entire run crashes** — the user gets a scary traceback and the agent never gets a chance to retry or try another file.

Instead, production agents:
1. **Retry only transient errors** (like `503` or I/O timeouts) with bounded exponential backoff.
2. **Never retry security/permanent errors** (like a blocked `../secret.env` traversal — retrying won't make it legal!).
3. **Feed structured error observations back** as plain dicts so the agent can explain the failure or pick a fallback step:

```python
observation = {
    "ok": False,
    "error_type": "ToolError",
    "attempts": 3,
    "message": "503 temporary outage",
}
print("Agent observes:", observation["error_type"], "-", observation["message"])
```
Output:
```text
Agent observes: ToolError - 503 temporary outage
```

---

## Part 3: Line-by-Line Walkthrough of `example_37.py`

1. **`class ToolError(Exception):` (lines 6–7):** Declares our minimal custom exception type for known, recoverable tool failures.
2. **`parse_retry_limit(raw_value)` (lines 10–19):** Shows `try`/`except ValueError`/`else`/`finally`, returning a structured dict (`{"ok": True, "limit": ...}` or `{"ok": False, "error_type": "ValueError", "message": ...}`).
3. **`flaky_log_fetch(attempt_number)` (lines 22–26):** Simulates a flaky dependency that raises `ToolError` on attempts 1 and 2, then recovers on attempt 3.
4. **`call_with_retry(func, max_attempts=3, base_delay=0.01)` (lines 29–46):** Loops `1..max_attempts`, catches `ToolError as exc`, computes `delay = base_delay * (2 ** (attempt - 1))`, sleeps with `time.sleep(delay)` before retrying, and returns either a success dict (in `else:`) or a final structured failure dict when attempts are exhausted.
5. **`main()` (lines 49–65):** Exercises parsing `'4'` and `'abc'`, recovering on attempt 3 of a flaky tool, and returning a clean failure observation (no crash!) when retries run out.

### Exact Output of `example_37.py`

```text
=== Lesson 37: Exceptions, Custom Errors & Retries ===

1) Parsing user limits safely:
  '4'   -> {'ok': True, 'limit': 4}
  'abc' -> {'ok': False, 'error_type': 'ValueError', 'message': "Invalid int: 'abc'"}

2) Calling flaky tool with exponential backoff:
  [Attempt 1/3] ToolError: 503 temporary outage on attempt 1
    -> Backing off for 0.01s before retry...
  [Attempt 2/3] ToolError: 503 temporary outage on attempt 2
    -> Backing off for 0.02s before retry...
  Final observation: {'ok': True, 'attempts': 3, 'data': 'ERROR 503 checkout resolved after failover'}

3) Exhausting retries returns error observation (no crash!):
  [Attempt 1/2] ToolError: timeout #1
    -> Backing off for 0.01s before retry...
  [Attempt 2/2] ToolError: timeout #2
  Final observation: {'ok': False, 'error_type': 'ToolError', 'attempts': 2, 'message': 'timeout #2'}
```

---

## Part 4: Common Errors & Fixes

### 1. Converting non-numeric text with `int()` -> `ValueError`
```python
int("abc")
```
Verbatim Python 3.12 error:
```text
ValueError: invalid literal for int() with base 10: 'abc'
```
**Fix:** Wrap the `int()` call in `try: ... except ValueError:`.

### 2. Placing bare `except:` before a specific `except` -> `SyntaxError`
```python
try:
    x = 1
except:
    pass
except ValueError:
    pass
```
Verbatim Python 3.12 error:
```text
SyntaxError: default 'except:' must be last (<str>, line 3)
```
**Fix:** Always catch specific exceptions (`except ValueError:`, `except ToolError:`) and avoid bare `except:` altogether.

### 3. Raising a plain string instead of an exception -> `TypeError`
```python
raise "bad tool"
```
Verbatim Python 3.12 error:
```text
TypeError: exceptions must derive from BaseException
```
**Fix:** Raise an `Exception` subclass such as `raise ToolError("bad tool")` or `raise ValueError("bad tool")`.

### 4. Raising a custom error before defining it -> `NameError`
```python
raise ToolError("missing definition")
```
Verbatim Python 3.12 error:
```text
NameError: name 'ToolError' is not defined
```
**Fix:** Define `class ToolError(Exception): pass` at module top level (or import it from your tools module) before using it.

### 5. Dividing by zero in metric/backoff math -> `ZeroDivisionError`
```python
10 / 0
```
Verbatim Python 3.12 error:
```text
ZeroDivisionError: division by zero
```
**Fix:** Guard denominators before dividing (`if count > 0:`).

---

## Part 5: Quick Check Quiz

1. Why is bare `except:` considered a serious bug in Python?
2. When does the `else:` block attached to a `try` statement execute?
3. What do the two lines `class ToolError(Exception): pass` accomplish?
4. With `base_delay = 0.5`, what are the delays after failure #1, #2, and #3 using exponential backoff?
5. Why should a `SandboxViolationError` (path traversal attempt) **not** be retried in a backoff loop?

<details>
<summary><b>Click to reveal answers</b></summary>

1. It silently catches *every* exception including programmer typos (`NameError`), logic bugs, and `KeyboardInterrupt`, hiding real failures.
2. Only when the `try:` block completes **without** raising any exception.
3. They define a new custom exception type named `ToolError` that inherits all standard error behavior from Python's built-in `Exception`.
4. `0.5s`, `1.0s`, and `2.0s` (`0.5 * 2^0`, `0.5 * 2^1`, `0.5 * 2^2`).
5. A sandbox violation is a deterministic security block, not a temporary glitch — retrying it wastes time and hammers the guard unnecessarily.

</details>

### Mini Extension Challenge
Add a `max_delay` cap (for example `min(delay, 0.05)`) to `call_with_retry()` in `example_37.py`, and test with `max_attempts=5` so the backoff never grows unboundedly.

---

## Run Commands

```bash
python3 module_07_files_errors_and_safety/lessons/lesson_37_exceptions_custom_errors_and_retries/example_37.py
python3 module_07_files_errors_and_safety/lessons/lesson_37_exceptions_custom_errors_and_retries/exercise_37.py
python3 module_07_files_errors_and_safety/lessons/lesson_37_exceptions_custom_errors_and_retries/solution_37.py
```
