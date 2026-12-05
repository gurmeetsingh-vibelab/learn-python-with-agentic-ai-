# Lesson 08: Exceptions, Retries & Tool-Failure Recovery

---

## Glossary: Key Terms Used in This Lesson (With Explanations & Examples)

| Term | Plain-English Explanation | Concrete Example |
| :--- | :--- | :--- |
| **Exception** | An error object Python creates and "throws" when something goes wrong at runtime (e.g., dividing by zero or bad input). | `10 / 0` raises `ZeroDivisionError` |
| **Traceback** | The red multi-line error report Python prints when an exception goes uncaught and stops your program. | `ValueError: invalid literal for int()` |
| **`try / except`** | Python's error-catching block: run risky code under `try:`, and recover safely under `except:` instead of crashing. | `try: int(s) except ValueError: return None` |
| **`as exc`** | Stores the caught exception object inside variable `exc` so you can read its message (`str(exc)`) or type (`type(exc).__name__`). | `except TimeoutError as exc: print(exc)` |
| **`else` (in `try`)** | Optional block that runs **only if** the `try:` block finished with zero exceptions. | `try: r = a / b except ZeroDivisionError: ... else: return r` |
| **`finally` (in `try`)** | Optional cleanup block that runs **always**, whether `try` succeeded, failed, or hit `return`. | `finally: conn.close()` |
| **`raise`** | Keyword used to trigger an exception on purpose when a rule is violated or to simulate a failure in tests. | `raise TimeoutError("Metrics timed out")` |
| **`float \| None` (Union Type)** | Type hint meaning a function returns either a `float` or `None` (`\|` reads as "or"). | `def safe_divide(...) -> float \| None:` |
| **`Callable[[], str]`** | Type hint from `typing` for a function that takes **zero** arguments (`[]`) and returns a `str`. | `def retry(tool_fn: Callable[[], str]):` |
| **`tuple[bool, str]`** | Type hint for a fixed 2-item pair: a `bool` success flag followed by a `str` message. | `return (True, "recovered")` |
| **`nonlocal`** | Keyword inside a nested function allowing it to modify a variable belonging to its outer enclosing function. | `nonlocal call_count; call_count += 1` |
| **`isinstance(x, bool)`** | Safely checks whether `x` is a boolean (`True`/`False`) before calling `int(x)`, avoiding Python's `int(True) == 1` trap. | `if isinstance(raw_value, bool): return None` |
| **`_` (Throwaway Variable)** | Convention meaning *"repeat the loop, I don't need the counter value."* | `for _ in range(3):` |
| **Transient Error** | A temporary failure (network blip, `TimeoutError`, HTTP `429`/`503`) that may succeed if retried. | Retry up to `max_attempts` |
| **Permanent Error** | A failure that retrying won't fix (`PermissionError`, `ValueError`, HTTP `401`/`404`)—fail fast instead of wasting retries! | `except PermissionError: return "TOOL_DENIED"` |
| **Error Observation** | Turning a failed tool call into a clear text message (`"TOOL_ERROR: ..."`) so the AI agent can adapt instead of crashing. | `return f"TOOL_ERROR: {exc}"` |

---

## Part 1: Core Python — Exceptions, `try/except/else/finally`, `nonlocal` & Typing

### 1.1 Built-in Exception Types You Meet Constantly
When Python encounters an error while running your code, it stops normal execution and raises a specific exception object describing *what* went wrong:
- `ZeroDivisionError`: dividing by zero (`10 / 0`)
- `ValueError`: right type, invalid value (`int("abc")`)
- `TypeError`: wrong type completely (`int(None)`, `"5" + 1`)
- `KeyError`: missing dictionary key (`{"a": 1}["b"]`)
- `FileNotFoundError`: opening a file that does not exist
- `TimeoutError` / `PermissionError` / `RuntimeError`: network timeout, access denied, or general runtime failure.

### 1.2 The Full `try / except / else / finally` Block
Python lets you wrap risky code in a `try` block and decide exactly how to handle each outcome:

```python
def safe_divide(a: float, b: float) -> float | None:
    try:
        result = a / b            # 1. Keep `try:` focused ONLY on the risky line
    except ZeroDivisionError:     # 2. Runs ONLY when dividing by zero
        return None
    else:                         # 3. Runs ONLY when `try` succeeded with NO error
        return result
```
Notice why **`else:`** is helpful: it separates *"code that might raise `ZeroDivisionError`"* from *"code that should only run if division succeeded"*, keeping your `try:` block small and readable.

When you also need guaranteed cleanup (closing a file, socket, or database connection) **no matter what happened**—even if an exception occurred or `return` ran—add **`finally:`**:
```python
try:
    data = read_socket()
finally:
    close_socket()   # Guaranteed to run whether `read_socket()` succeeds or crashes!
```

### 1.3 Catching Multiple Exception Types & Reading `as exc`
- **Multiple types in one `except`:** wrap them in parentheses `(ValueError, TypeError)`:
  ```python
  try:
      val = int(raw_value)
  except (ValueError, TypeError):
      return None
  ```
- **Multiple separate `except` blocks (Order matters!):** Put specific exceptions (`TimeoutError`, `PermissionError`) **before** a broad `except Exception as exc:`. Python checks `except` clauses from top to bottom and stops at the first match—so if `except Exception:` came first, your `PermissionError` handler would never run!
- **Capturing the exception object with `as exc`:**
  ```python
  except TimeoutError as exc:
      last_error = str(exc)   # Extracts e.g. "Metrics gateway timed out"
  ```

### 1.4 Raising Exceptions (`raise`) & Custom Exception Classes
You can trigger an exception intentionally with **`raise`**:
```python
raise TimeoutError("Metrics gateway timed out")
```
You can also define your own descriptive exception by subclassing `Exception` or a built-in error:
```python
class SandboxSecurityError(PermissionError):
    """Raised when a tool tries to escape the workspace folder."""
```
Because `SandboxSecurityError` inherits from `PermissionError`, any handler catching `PermissionError` catches `SandboxSecurityError` automatically!

### 1.5 Nested Functions & `nonlocal`
In tests and demos, we often define a small helper function inside `main()` or `run_checks()` that counts how many times it has been called:
```python
def main() -> None:
    call_count = 0                    # Lives in main()'s local scope

    def flaky_metrics_api() -> str:   # Nested helper function defined inside main()
        nonlocal call_count           # Required to reassign outer `call_count`!
        call_count += 1
        ...
```
Why does Python require **`nonlocal call_count`**?
- **Reading** an outer variable inside a nested function works automatically.
- **Reassigning** it (`call_count += 1` is shorthand for `call_count = call_count + 1`) makes Python assume `call_count` is a brand-new local variable inside `flaky_metrics_api()`—so reading the right-hand `call_count` before it has a value raises `UnboundLocalError`!
- Writing `nonlocal call_count` tells Python: *"Do not create a new local variable; update the `call_count` from the enclosing function."*

### 1.6 Decoding `float | None`, `Callable[[], str]`, `for _ in ...` & `bool` as `int`
- **`float | None`**: A union type hint meaning *"returns a `float` OR `None`"* (`|` reads as "or").
- **`Callable[[], str]`**: A type hint from `typing` for a function that takes **zero arguments (`[]`)** and returns a **`str`** (such as `flaky_metrics_api`). If it took `(int, str)` and returned `bool`, it would be `Callable[[int, str], bool]`.
- **`for _ in range(max_attempts):`**: Uses `_` as a throwaway loop variable when you only care about repeating `max_attempts` times.
- **The `int(True) == 1` Python trap:** In Python, `bool` is a subclass of `int` (`int(True)` returns `1`, `int(False)` returns `0`)! Always check `if isinstance(raw_value, bool): return None` before calling `int(raw_value)` when validating numbers.

---

## Part 2: Agentic AI Concepts Explained Simply (With Examples & Output)

### 2.1 Why Resilient Agents Distinguish Transient vs. Permanent Errors
External APIs, databases, and LLM endpoints fail in production all the time. A well-engineered agent classifies tool failures into two buckets:
1. **Transient errors (`TimeoutError`, HTTP `429` Rate Limit, HTTP `503` Unavailable):** Temporary blips that often succeed on a retry up to `max_attempts` (in production, with short backoff delays like `0.2s -> 0.4s -> 0.8s`).
2. **Permanent errors (`PermissionError`, `ValueError`, HTTP `401`/`404`):** Retrying will *never* grant missing permissions or fix bad input—fail fast immediately and save time and quota!

Never let a tool exception crash the entire agent session. Instead, convert failures into clear **error observation strings** (`"TOOL_ERROR: ..."` or `"TOOL_DENIED: ..."`). On the next Think step, the LLM reads that observation, chooses an alternate tool, or reports the issue honestly.

### 2.2 Example 1: Self-Healing Tool Wrapper (Retrying Transient `TimeoutError`)
Watch how `call_tool_with_retry` recovers when a flaky API fails twice with `TimeoutError` and succeeds on attempt 3:

```python
from typing import Callable

def call_tool_with_retry(tool_fn: Callable[[], str], max_attempts: int = 3) -> str:
    last_error = ""
    for attempt in range(1, max_attempts + 1):
        try:
            return f"OK (attempt {attempt}): {tool_fn()}"
        except TimeoutError as exc:
            last_error = str(exc)
            print(f"  [Attempt {attempt}/{max_attempts}] TimeoutError -> retrying...")
        except PermissionError as exc:
            return f"TOOL_DENIED: {exc}"
    return f"TOOL_ERROR: Failed after {max_attempts} attempts ({last_error})"

calls = 0
def flaky_api() -> str:
    global calls
    calls += 1
    if calls < 3:
        raise TimeoutError("Metrics gateway timed out")
    return "cpu=42%, error_rate=0.1%"

print(call_tool_with_retry(flaky_api, max_attempts=3))
```
**Output:**
```text
  [Attempt 1/3] TimeoutError -> retrying...
  [Attempt 2/3] TimeoutError -> retrying...
OK (attempt 3): cpu=42%, error_rate=0.1%
```

### 2.3 Example 2: Failing Fast on Permanent Errors vs. Exhausting Retries
Notice how `PermissionError` stops immediately on Attempt 1 (`TOOL_DENIED`), whereas a persistent `TimeoutError` exhausts `max_attempts` cleanly without crashing:

```python
from typing import Callable

def call_tool_with_retry(tool_fn: Callable[[], str], max_attempts: int = 3) -> str:
    last_error = ""
    for attempt in range(1, max_attempts + 1):
        try:
            return f"OK (attempt {attempt}): {tool_fn()}"
        except TimeoutError as exc:
            last_error = str(exc)
        except PermissionError as exc:
            return f"TOOL_DENIED: {exc}"
    return f"TOOL_ERROR: Failed after {max_attempts} attempts ({last_error})"

def down_api() -> str:
    raise TimeoutError("Upstream unreachable")

def forbidden_api() -> str:
    raise PermissionError("Missing admin scope")

print(call_tool_with_retry(down_api, max_attempts=2))
print(call_tool_with_retry(forbidden_api, max_attempts=3))
```
**Output:**
```text
TOOL_ERROR: Failed after 2 attempts (Upstream unreachable)
TOOL_DENIED: Missing admin scope
```

---

## Practice: Run the Example & Exercise

All step-by-step code explanations, syntax notes, and worked examples are documented directly inside the Python files:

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
