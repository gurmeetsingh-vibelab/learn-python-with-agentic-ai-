# Lesson 08: Exceptions, Retries & Tool-Failure Recovery

---

## Part 1: Core Python — Exceptions, Retries & Tool-Failure Recovery

### What Is an Exception?
When something goes wrong while Python runs your code—dividing by zero, converting `"abc"` into an `int`, or opening a missing file—Python stops and **raises an exception** (an error object).

Without handling it, your whole program crashes! With **`try` / `except`**, you catch the error and recover gracefully:

```python
raw = "not_a_number"
try:
    number = int(raw)          # Might fail!
except ValueError as err:
    print(f"Could not convert '{raw}': {err}")
    number = 0                 # Safe fallback
```

### The Full `try` / `except` / `else` / `finally` Block
- `try:` Code that might raise an error.
- `except SomeError:` Runs **only if** `SomeError` happened.
- `else:` Runs **only if** no error happened inside `try`.
- `finally:` Runs **always** (cleanup code, even if an error occurred).

### Raising Your Own Errors (`raise`) & Custom Exceptions
Sometimes *your* code needs to signal an error—for example, a tool receiving invalid input:
```python
class ToolExecutionError(Exception):
    """Raised when an external agent tool fails."""

def check_port(port: int) -> int:
    if port <= 0:
        raise ValueError("Port must be positive")
    return port
```

---

## Part 2: Why This Matters in Agentic AI

In production, external APIs time out, rate-limit (`429`), or return temporary `503` errors. A brittle agent crashes on the first exception; a **resilient agent**:
1. **Retries transient failures** (using bounded retries + backoff delay).
2. **Never crashes the agent loop on tool errors:** Instead, it catches the exception and returns a **structured error observation** (e.g. `"TOOL_ERROR: Timeout after 3 retries"`) so the LLM can try a different tool or inform the user!

---

## Part 3: Walkthrough of `example_08.py`

In [example_08.py](example_08.py):
1. **Part A (Simple Basics):** Shows converting user strings safely with `try / except ValueError` and dividing safely without crashing on `ZeroDivisionError`.
2. **Part B (Self-Healing Tool Retry Wrapper):**
   - `FlakyAPITool` fails with `TimeoutError` on calls 1 and 2, then succeeds on call 3.
   - `call_tool_with_retry(fn, max_attempts=3)` catches `TimeoutError`, retries up to `max_attempts`, and if all attempts fail, returns `"TOOL_ERROR: ..."` instead of crashing the agent.

---

## Part 4: Guide for `exercise_08.py`

Open [exercise_08.py](exercise_08.py) and implement two functions:
1. `safe_parse_positive_int(raw_value)`:
   - Convert `raw_value` using `int(raw_value)` inside `try / except (ValueError, TypeError)`.
   - Return `None` if conversion fails OR if the resulting number is `<= 0`.
2. `retry_operation(operation, max_attempts)`:
   - Loop `attempt` from `1` to `max_attempts`.
   - Call `operation()` inside `try:`. If it succeeds, return `(True, result)`.
   - Catch `Exception as exc:` and keep the last error; after the loop finishes, return `(False, f"FAILED after {max_attempts} attempts: {last_error}")`.

Run `example_08.py` and `exercise_08.py`:
```bash
python module_03_resilience_files_and_testing/lessons/lesson_08_exceptions_retries_and_recovery/example_08.py
python module_03_resilience_files_and_testing/lessons/lesson_08_exceptions_retries_and_recovery/exercise_08.py
```

---

## Common Pitfalls

1. **Bare `except:` clauses:** Never write `except:` with nothing after it—it even catches `Ctrl+C` (`KeyboardInterrupt`)! Catch specific errors like `ValueError`, `TimeoutError`, or `Exception`.
2. **Silent swallowing:** Catching an error and returning `""` with no message hides bugs. Always log or return a clear error observation.
3. **Retrying forever:** Always cap retries (`max_attempts=3`) and distinguish permanent errors (e.g., `PermissionError`) from transient ones (`TimeoutError`).

### Quick Check Questions
1. Why is `except:` without an exception type considered bad practice?
2. Why should an agent tool return a structured error string instead of crashing the whole program?
3. What is the difference between `else:` and `finally:` in a `try` block?
