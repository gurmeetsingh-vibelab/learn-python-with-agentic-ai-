# Lesson 08: Exceptions, Retries & Tool-Failure Recovery

---

## Glossary: Key Terms Used in This Lesson (With Explanations & Examples)

| Term | Plain-English Explanation | Concrete Example |
| :--- | :--- | :--- |
| **Exception** | An error object Python creates and "throws" when something goes wrong at runtime (e.g., dividing by zero or bad input). | `10 / 0` raises `ZeroDivisionError` |
| **Traceback** | The red multi-line error report Python prints when an exception is uncaught and stops your program. | `ValueError: invalid literal for int()` |
| **`try / except`** | Python's error-catching block: run risky code under `try:`, and recover safely under `except:` instead of crashing. | `try: int(s) except ValueError: return None` |
| **`as exc`** | Stores the caught exception object inside variable `exc` so you can read or log its error message (`str(exc)`). | `except TimeoutError as exc: print(exc)` |
| **`else` (in `try`)** | Optional block that runs **only if** the `try:` block finished with zero exceptions. | `try: r = a / b except ZeroDivisionError: ... else: return r` |
| **`finally` (in `try`)** | Optional cleanup block that runs **always**, whether `try` succeeded, failed, or hit `return`. | `finally: conn.close()` |
| **`raise`** | Keyword used to trigger an exception on purpose when a rule is violated. | `raise TimeoutError("Metrics timed out")` |
| **`int \| None` (Union Type)** | Type hint meaning a function returns either an `int` or `None` (`\|` reads as "or"). | `def safe_divide(...) -> float \| None:` |
| **`Callable[[], str]`** | Type hint from `typing` for a function that takes **zero** arguments (`[]`) and returns a `str`. | `def retry(tool_fn: Callable[[], str]):` |
| **`nonlocal`** | Keyword inside a nested function allowing it to modify a variable belonging to its outer enclosing function. | `nonlocal call_count; call_count += 1` |
| **`_` (Throwaway Variable)** | Convention meaning *"repeat the loop, I don't need the counter value."* | `for _ in range(3):` |
| **Transient Error** | A temporary failure (network blip, `TimeoutError`, HTTP `429`/`503`) that may succeed if retried. | Retry up to `max_attempts` |
| **Permanent Error** | A failure that retrying won't fix (`PermissionError`, `ValueError`, HTTP `401`/`404`)—fail fast instead of wasting retries! | `except PermissionError: return "TOOL_DENIED"` |
| **Error Observation** | Turning a failed tool call into a clear text message (`"TOOL_ERROR: ..."`) so the AI agent can adapt instead of crashing. | `return f"TOOL_ERROR: {exc}"` |

---

## Part 1: Core Python — Every Concept & Syntax Used in Lesson 08

### 1.1 Built-in Exception Types You Meet Constantly
When Python hits an error at runtime, it raises a specific exception class:
- `ZeroDivisionError`: `10 / 0`
- `ValueError`: right type, invalid value (`int("abc")`)
- `TypeError`: wrong type completely (`int(None)`, `"5" + 1`)
- `KeyError`: missing dictionary key (`{"a": 1}["b"]`)
- `FileNotFoundError`: opening a file that doesn't exist
- `TimeoutError` / `PermissionError` / `RuntimeError`: network timeout, access denied, or general runtime failure.

### 1.2 The Full `try / except / else / finally` Block
```python
def safe_divide(a: float, b: float) -> float | None:
    try:
        result = a / b            # 1. Keep `try:` focused ONLY on the risky line
    except ZeroDivisionError:     # 2. Runs ONLY when dividing by zero
        return None
    else:                         # 3. Runs ONLY when `try` succeeded with NO error
        return result
```
And if you need cleanup code that runs **no matter what** (even after `return` or an exception), add `finally:`:
```python
try:
    data = read_socket()
finally:
    close_socket()   # Guaranteed to run!
```

### 1.3 Catching Multiple Exception Types & Reading `as exc`
- **Multiple types in one `except`:** wrap them in parentheses `(ValueError, TypeError)`:
  ```python
  try:
      val = int(raw_value)
  except (ValueError, TypeError):
      return None
  ```
- **Multiple separate `except` blocks (Order matters!):** Put specific exceptions (`TimeoutError`, `PermissionError`) **before** a broad `except Exception as exc:`. If `except Exception:` came first, it would catch *everything* and your `PermissionError` block would never run!
- **Capturing the message with `as exc`:**
  ```python
  except TimeoutError as exc:
      last_error = str(exc)   # Extracts e.g. "Metrics gateway timed out"
  ```

### 1.4 Raising Exceptions (`raise`) & Custom Exception Classes
You trigger an exception intentionally with `raise`:
```python
raise TimeoutError("Metrics gateway timed out")
```
You can also create your own descriptive exception by subclassing `Exception` or a built-in error:
```python
class SandboxSecurityError(PermissionError):
    """Raised when a tool tries to escape the workspace folder."""
```
Because `SandboxSecurityError` inherits from `PermissionError`, any code catching `PermissionError` catches it too!

### 1.5 Nested Functions & `nonlocal` (Seen in `example_08.py` & `exercise_08.py`!)
Look at lines 48–55 of `example_08.py`:
```python
def main() -> None:
    call_count = 0                    # Lives in main()'s local scope

    def flaky_metrics_api() -> str:   # Nested helper function defined inside main()
        nonlocal call_count           # Without this, `call_count += 1` crashes with UnboundLocalError!
        call_count += 1
        ...
```
Why does Python require **`nonlocal call_count`**?
- Reading an outer variable inside a nested function works automatically.
- **Reassigning** it (`call_count += 1` is `call_count = call_count + 1`) makes Python treat `call_count` as a brand-new local variable inside `flaky_metrics_api()`—so reading the right-hand `call_count` before it has a value raises `UnboundLocalError`!
- Writing `nonlocal call_count` tells Python: *"Update the `call_count` variable from the enclosing `main()` function."*

### 1.6 Decoding `float | None`, `Callable[[], str]`, `for _ in ...` & `bool` as `int`
- **`float | None`**: Union type meaning *"returns a `float` OR `None`"* (`|` means "or").
- **`Callable[[], str]`**: Type hint for a function taking **zero arguments (`[]`)** and returning a **`str`** (such as `flaky_metrics_api()`).
- **`for _ in range(max_attempts):`**: Uses `_` as a throwaway loop variable when you only care about repeating `max_attempts` times.
- **The `int(True) == 1` Python trap:** In Python, `bool` is a subclass of `int` (`int(True)` -> `1`, `int(False)` -> `0`)! Always check `if isinstance(raw_value, bool): return None` before calling `int(raw_value)` when validating numbers.

---

## Part 2: Agentic AI Concepts Explained Simply

### 2.1 Why Resilient Agents Distinguish Transient vs. Permanent Errors
External APIs fail in production all the time. A well-engineered agent classifies failures into two buckets:
1. **Transient (`TimeoutError`, `429`, `503`):** Retry up to `max_attempts` (in production, add short exponential backoff delays like `0.2s -> 0.4s -> 0.8s`).
2. **Permanent (`PermissionError`, `ValueError`, `401`):** Do **not** waste time retrying—return `"TOOL_DENIED: ..."` immediately.

### 2.2 Converting Crashes into Structured Observations
Never let a tool exception crash the entire agent session! Instead, return a clean string observation like `"TOOL_ERROR: Failed after 2 attempts (Upstream unreachable)"`. On the next Think step, the LLM sees that failure, tries an alternative tool, or reports the outage honestly to the user.

---

## Part 3: Line-by-Line Walkthrough of `example_08.py`

Open [example_08.py](example_08.py) and trace every case:

1. **Part A (`Simple Try / Except Basics`, Lines 40–42):**
   - `safe_divide(10, 2)` -> `try` succeeds -> `else:` returns `5.0`.
   - `safe_divide(10, 0)` -> `ZeroDivisionError` caught -> returns `None`.
2. **Part B (`Agent Tool Retry & Recovery`, Lines 47–65):**
   - **`flaky_metrics_api` (`max_attempts=3`):**
     - Attempt 1: `call_count` becomes `1 < 3` -> raises `TimeoutError` -> caught, prints retry message.
     - Attempt 2: `call_count` becomes `2 < 3` -> raises `TimeoutError` -> caught, prints retry message.
     - Attempt 3: `call_count` becomes `3` -> returns `"cpu=42%, error_rate=0.1%"` -> wrapper returns `"OK (attempt 3): cpu=42%, error_rate=0.1%"`.
   - **`always_failing_api` (`max_attempts=2`):** Fails twice with `TimeoutError`, loop finishes, returns `"TOOL_ERROR: Failed after 2 attempts (Upstream unreachable)"`.
   - **`forbidden_api` (`max_attempts=3`):** Raises `PermissionError` on Attempt 1 -> caught immediately -> returns `"TOOL_DENIED: Missing admin scope"` without wasting Attempts 2 and 3!

---

## Part 4: Step-by-Step Guide for `exercise_08.py`

Open [exercise_08.py](exercise_08.py) and implement both functions:

### Task 1: `safe_parse_positive_int(raw_value: object) -> int | None`
1. Reject booleans explicitly: `if isinstance(raw_value, bool): return None`.
2. Try converting `val = int(raw_value)` inside `try / except (ValueError, TypeError): return None` (`TypeError` catches `None`, `ValueError` catches `"abc"`).
3. Check `if val <= 0: return None`, else `return val`.

### Task 2: `retry_operation(operation: Callable[[], str], max_attempts: int) -> tuple[bool, str]`
1. Initialize `last_error = ""`.
2. Loop `for _ in range(max_attempts):`:
   - Inside `try:`: call `result = operation()` and `return (True, result)` right away.
   - Inside `except Exception as exc:`: save `last_error = str(exc)`.
3. After the loop ends without success, `return (False, f"FAILED after {max_attempts} attempts: {last_error}")`.

Run both files:
```bash
python module_03_resilience_files_and_testing/lessons/lesson_08_exceptions_retries_and_recovery/example_08.py
python module_03_resilience_files_and_testing/lessons/lesson_08_exceptions_retries_and_recovery/exercise_08.py
```

---

## Common Pitfalls

1. **Writing bare `except:`:** Catches `Ctrl+C` (`KeyboardInterrupt`) and `SystemExit`. Always write at least `except Exception as exc:`.
2. **Forgetting `nonlocal` when updating an outer counter inside a nested test function:** Raises `UnboundLocalError`.
3. **Forgetting `isinstance(raw_value, bool)` before `int(raw_value)`:** `int(True)` silently becomes `1`!
4. **Retrying permanent errors (`PermissionError` / `ValueError`):** Wastes time and creates noisy duplicate logs.

### Quick Check Questions
1. Why is bare `except:` dangerous compared to `except Exception as exc:`? *(Answer: Bare `except:` catches `KeyboardInterrupt` and `SystemExit`, making scripts hard to stop and hiding system exits.)*
2. Why does `flaky_metrics_api` need `nonlocal call_count`? *(Answer: Because it reassigns `call_count += 1` on a variable defined in the enclosing `main()` function.)*
3. What does `Callable[[], str]` mean? *(Answer: A function taking zero arguments and returning a `str`.)*
4. Why does `example_08.py` catch `PermissionError` before returning instead of retrying 3 times? *(Answer: `PermissionError` is permanent—retrying will always fail.)*
5. What does `int(True)` evaluate to in Python, and how do we guard against it? *(Answer: `1`; check `isinstance(x, bool)` first.)*
