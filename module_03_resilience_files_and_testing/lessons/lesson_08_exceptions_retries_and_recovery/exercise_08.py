"""Lesson 08 Exercise: Safe Input Parsing & Bounded Retry Helper.

WHAT WE ARE BUILDING:
Two resilience primitives used in agent tool validation and execution:
  1. `safe_parse_positive_int(raw_value)` -> `int | None`: safely parses user or
     model arguments into a positive integer without crashing or accepting booleans.
  2. `retry_operation(operation, max_attempts)` -> `tuple[bool, str]`: retries a
     zero-argument callable up to `max_attempts` times and returns `(success, message)`.

WHY IT MATTERS:
LLMs frequently pass malformed arguments (`"abc"`, `None`, `0`, or `True`) to tools,
and external APIs suffer transient glitches. Guarding inputs and bounding retries
keeps your agent loop predictable and crash-free.

HOW IT WORKS:
1. Replace `raise NotImplementedError(...)` inside `safe_parse_positive_int` and
   `retry_operation` with your implementation.
2. Run this file to verify against the built-in `assert` self-checks:
       python module_03_resilience_files_and_testing/lessons/lesson_08_exceptions_retries_and_recovery/exercise_08.py
"""

from typing import Callable


def safe_parse_positive_int(raw_value: object) -> int | None:
    """Convert `raw_value` to a positive integer (> 0), or return None if invalid.

    Worked Examples:
    - `"42"` -> `42`
    - `"0"`, `"-3"`, `"abc"`, `None`, `True` -> `None`

    Step-by-step hints:
    1. Check `if isinstance(raw_value, bool): return None` FIRST!
       (In Python, `bool` subclasses `int`, so `int(True)` silently returns `1`.)
    2. Inside `try:`, convert `val = int(raw_value)` (add `# type: ignore[arg-type]` if needed).
    3. Catch `(ValueError, TypeError)` and `return None`
       (`ValueError` catches `"abc"`; `TypeError` catches `None`).
    4. Check `if val <= 0: return None`, otherwise `return val`.
    """
    # TODO: Implement safe_parse_positive_int
    raise NotImplementedError("Implement safe_parse_positive_int()")


def retry_operation(operation: Callable[[], str], max_attempts: int) -> tuple[bool, str]:
    """Run `operation()` (0-arg function returning str) up to `max_attempts` times.

    Worked Examples:
    - Succeeds on 2nd try with `"recovered"` -> returns `(True, "recovered")`
    - Fails all 2 tries raising `ValueError("bad upstream")` -> returns
      `(False, "FAILED after 2 attempts: bad upstream")`

    Step-by-step hints:
    1. Initialize `last_error = ""`.
    2. Use throwaway `_` when the loop index isn't needed: `for _ in range(max_attempts):`
       - Inside `try:`, call `result = operation()` and `return (True, result)`.
       - Inside `except Exception as exc:`, save `last_error = str(exc)`.
    3. After the loop ends, `return (False, f"FAILED after {max_attempts} attempts: {last_error}")`.
    """
    # TODO: Implement retry_operation
    raise NotImplementedError("Implement retry_operation()")


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    assert safe_parse_positive_int("42") == 42
    assert safe_parse_positive_int(7) == 7
    assert safe_parse_positive_int(True) is None
    assert safe_parse_positive_int("0") is None
    assert safe_parse_positive_int("-3") is None
    assert safe_parse_positive_int("abc") is None
    assert safe_parse_positive_int(None) is None

    attempts = 0

    def succeed_on_second() -> str:
        # `nonlocal` allows this nested helper to increment `attempts` in `run_checks()`.
        nonlocal attempts
        attempts += 1
        if attempts == 1:
            raise RuntimeError("temporary glitch")
        return "recovered"

    assert retry_operation(succeed_on_second, 3) == (True, "recovered")

    def always_fail() -> str:
        raise ValueError("bad upstream")

    ok, msg = retry_operation(always_fail, 2)
    assert ok is False
    assert "FAILED after 2 attempts" in msg
    assert "bad upstream" in msg
    print("All Lesson 08 checks passed!")


if __name__ == "__main__":
    run_checks()
