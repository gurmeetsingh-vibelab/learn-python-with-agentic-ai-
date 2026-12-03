# Lesson 08: Exceptions, Retries & Tool-Failure Recovery

---

## Part 1: Core Python — Exception Handling, Custom Errors & Closures

### 1.1 How Exceptions Work
When Python hits an impossible operation at runtime—like `10 / 0` (`ZeroDivisionError`), `int("abc")` (`ValueError`), `open("missing.txt")` (`FileNotFoundError`), or `d["missing"]` (`KeyError`)—it **raises an exception**. Uncaught exceptions immediately terminate your program with a traceback.

### 1.2 The Full `try / except / else / finally` Structure
```python
def parse_port(raw: str) -> int | None:
    try:
        port = int(raw)                 # 1. Risky operation
    except (ValueError, TypeError) as exc:
        print(f"Bad port ({exc})")     # 2. Runs ONLY if ValueError or TypeError occurred
        return None
    else:
        print("Parsed cleanly!")        # 3. Runs ONLY if `try` succeeded with NO error
        return port
    finally:
        print("Cleanup check done.")    # 4. Runs ALWAYS (even if a return happened!)
```
**Why `else:` exists:** Putting extra code inside `try:` can accidentally catch errors from *later* lines that you didn't intend to catch! Keep `try:` as small as possible and put follow-up success logic in `else:`.

### 1.3 Raising Errors (`raise`) & Custom Exception Classes
You can raise exceptions yourself when a rule is violated, and create meaningful domain exceptions by subclassing `Exception`:
```python
class SandboxSecurityError(PermissionError):
    """Raised when a tool tries to access a file outside the allowed workspace."""

def check_limit(n: int) -> None:
    if n <= 0:
        raise ValueError(f"Expected positive limit, got {n}")
```
Notice how `SandboxSecurityError(PermissionError)` inherits from `PermissionError`—so callers catching `PermissionError` OR `SandboxSecurityError` will both catch it cleanly!

### 1.4 Transient vs. Permanent Errors (And Why Retries Must Be Selective)
- **Transient errors** (`TimeoutError`, `ConnectionError`, HTTP `429`/`503`): Worth retrying 2–3 times (ideally with short delay / exponential backoff like `0.2s -> 0.4s -> 0.8s`).
- **Permanent errors** (`PermissionError`, `ValueError`, HTTP `401 Unauthorized`, `404 Not Found`): Retrying 10 times will fail 10 times and waste time/money—fail fast!

---

## Part 2: Why This Matters in Agentic AI

In production, external tools fail constantly—databases lock, search APIs time out, and LLMs pass wrong argument types.
A naive script crashes the whole agent session on the first exception. A **self-healing agent**:
1. **Retries transient network/timeout errors** silently behind the scenes up to `max_attempts`.
2. **Converts unrecoverable tool errors into structured observations** (`"TOOL_ERROR: Timeout after 3 attempts"` or `"TOOL_DENIED: Missing scope"`) and hands that text back into the agent loop!
3. Because the LLM *reads* that observation on the next Think step, it can switch to a backup tool, fix its arguments, or give the user an honest partial answer!

---

## Part 3: Walkthrough of `example_08.py`

In [example_08.py](example_08.py):
1. **Part A (`Simple try / except Basics`):** `safe_divide(10, 0)` catches `ZeroDivisionError` and returns `None` instead of crashing.
2. **Part B (`Agent Tool Retry & Recovery`):**
   - `call_tool_with_retry(tool_fn, max_attempts=3)` loops up to `max_attempts`:
     - Uses `nonlocal call_count` inside `flaky_metrics_api` (note: `nonlocal` lets an inner nested function update a variable defined in its enclosing function `main()`!).
     - Calls 1 and 2 raise `TimeoutError` -> caught and retried; Call 3 succeeds!
     - `always_failing_api` exhausts 2 attempts -> returns `"TOOL_ERROR: Failed after 2 attempts ..."`.
     - `forbidden_api` raises `PermissionError` -> caught in a separate `except PermissionError:` block and returns `"TOOL_DENIED: ..."` immediately **without wasting retries**!

---

## Part 4: Guide for `exercise_08.py`

In [exercise_08.py](exercise_08.py), implement two helpers:

1. **`safe_parse_positive_int(raw_value)`**
   - Watch the Python `bool` trap! In Python, `int(True)` is `1` (not a `ValueError`!). Check `if isinstance(raw_value, bool): return None` first!
   - Wrap `val = int(raw_value)` inside `try / except (ValueError, TypeError): return None`.
   - Check `if val <= 0: return None`, else `return val`.

2. **`retry_operation(operation, max_attempts)`**
   - Initialize `last_error = ""`.
   - Loop `for _ in range(max_attempts):`:
     - Inside `try:`, call `result = operation()` and return `(True, result)` immediately.
     - Inside `except Exception as exc:`, record `last_error = str(exc)`.
   - After the loop finishes without returning, return `(False, f"FAILED after {max_attempts} attempts: {last_error}")`.

Run both files:
```bash
python module_03_resilience_files_and_testing/lessons/lesson_08_exceptions_retries_and_recovery/example_08.py
python module_03_resilience_files_and_testing/lessons/lesson_08_exceptions_retries_and_recovery/exercise_08.py
```

---

## Common Pitfalls

1. **Bare `except:` (no exception type):** Catches system signals like `KeyboardInterrupt` (`Ctrl+C`) and `SystemExit`, making your script impossible to stop cleanly! Always write at least `except Exception as exc:`.
2. **Retrying permanent errors:** Never retry `PermissionError` or `ValueError`—fix the inputs or report back to the agent immediately.
3. **Swallowing exceptions silently (`except Exception: pass`):** Always log or return the error reason so bugs aren't invisible.

### Quick Check Questions
1. Why is `except:` without an exception type dangerous? *(Answer: It catches `KeyboardInterrupt` and `SystemExit`, hiding fatal signals and making debugging difficult.)*
2. Why does `example_08.py` catch `PermissionError` separately from `TimeoutError`? *(Answer: `TimeoutError` is transient and worth retrying; `PermissionError` is permanent and should fail fast.)*
3. What does `int(True)` return in Python? *(Answer: `1` — because `bool` subclasses `int`.)*
