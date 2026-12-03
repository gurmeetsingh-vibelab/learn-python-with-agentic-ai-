"""Lesson 08 Exercise: Safe Input Parsing & Bounded Retry Helper.

Goal:
Practice catching specific exceptions (`ValueError`, `TypeError`) and building a
reusable retry wrapper that returns structured `(success, message)` results.

How to solve:
1. Complete `safe_parse_positive_int` and `retry_operation`.
2. Run this file to verify:
       python module_03_resilience_files_and_testing/lessons/lesson_08_exceptions_retries_and_recovery/exercise_08.py
"""

from typing import Callable


def safe_parse_positive_int(raw_value: object) -> int | None:
    """Convert `raw_value` to a positive integer (> 0), or return None if invalid.

    Step-by-step hints:
    1. Inside `try:`, convert `val = int(raw_value)` (note: `bool` like True shouldn't sneak in if you check `isinstance(raw_value, bool)` first!).
    2. Catch `(ValueError, TypeError)` and return `None`.
    3. If `val <= 0`, return `None`; otherwise return `val`.
    """
    # TODO: Implement safe_parse_positive_int
    raise NotImplementedError("Implement safe_parse_positive_int()")


def retry_operation(operation: Callable[[], str], max_attempts: int) -> tuple[bool, str]:
    """Run `operation()` up to `max_attempts` times.

    Step-by-step hints:
    1. Loop `for _ in range(max_attempts):`
    2. Inside `try:`, call `result = operation()` and immediately `return (True, result)`.
    3. Inside `except Exception as exc:`, save `last_error = str(exc)`.
    4. After the loop ends, `return (False, f"FAILED after {max_attempts} attempts: {last_error}")`.
    """
    # TODO: Implement retry_operation
    raise NotImplementedError("Implement retry_operation()")


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    assert safe_parse_positive_int("42") == 42
    assert safe_parse_positive_int(7) == 7
    assert safe_parse_positive_int("0") is None
    assert safe_parse_positive_int("-3") is None
    assert safe_parse_positive_int("abc") is None
    assert safe_parse_positive_int(None) is None

    attempts = 0

    def succeed_on_second() -> str:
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
