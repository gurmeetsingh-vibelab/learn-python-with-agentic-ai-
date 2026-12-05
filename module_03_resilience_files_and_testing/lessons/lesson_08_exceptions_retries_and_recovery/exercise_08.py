"""Lesson 08 Exercise: Safe Input Parsing & Bounded Retry Helper.

THE BIG PICTURE:
This is Step 2 of 3 in building the Resilient Log Agent (`project_resilient_log_agent`):
  - Step 1 (Lesson 07): Sandboxed `pathlib` reads & append-only `.jsonl` audit writes.
  - Step 2 (Lesson 08): Input validation & bounded retries for flaky log tools.
  - Step 3 (Lesson 09): Structured JSON logging & deterministic `unittest` doubles.

THE PROBLEM WE ARE SOLVING:
LLMs frequently pass malformed arguments (`"abc"`, `None`, `0`, or `True`) to tools like
`max_lines`, and external log services suffer transient glitches. Guarding inputs with
`safe_parse_positive_int()` and bounding retries with `retry_operation()` keeps your
agent loop predictable and crash-free.

HOW IT WORKS:
1. Replace `raise NotImplementedError(...)` inside `safe_parse_positive_int` and
   `retry_operation` with your implementation.
2. Run this file to verify each check, see a live scenario demo, and try the playground:
       python module_03_resilience_files_and_testing/lessons/lesson_08_exceptions_retries_and_recovery/exercise_08.py
"""

import sys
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


def _run_live_demo_and_playground() -> None:
    """Run a quick live scenario using the learner's functions, then optional playground."""
    print("\n=== LIVE SCENARIO DEMO ===")
    for raw in ("100", "0", "True", "oops"):
        parsed = safe_parse_positive_int(raw if raw != "True" else True)
        print(f"  safe_parse_positive_int({raw!r}) -> {parsed}")

    calls = 0

    def fetch_tail() -> str:
        nonlocal calls
        calls += 1
        if calls < 2:
            raise TimeoutError("Temporary socket reset")
        return "42 log lines fetched"

    print("  retry_operation(fetch_tail, 3) ->", retry_operation(fetch_tail, 3))

    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        print("\n=== INTERACTIVE PLAYGROUND (Enter for default, 'q' to quit) ===")
        while True:
            try:
                raw = input("Enter raw max_lines value [50]: ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nExiting playground.")
                break
            if raw.lower() in {"q", "quit", "exit"}:
                break
            candidate = raw or "50"
            print("  safe_parse_positive_int ->", safe_parse_positive_int(candidate))


def run_checks() -> None:
    """Self-test checks with friendly [PASS]/[FAIL]/[TODO] output."""

    def check_parse_valid() -> None:
        assert safe_parse_positive_int("42") == 42
        assert safe_parse_positive_int(7) == 7

    def check_parse_rejects_invalid() -> None:
        assert safe_parse_positive_int(True) is None
        assert safe_parse_positive_int("0") is None
        assert safe_parse_positive_int("-3") is None
        assert safe_parse_positive_int("abc") is None
        assert safe_parse_positive_int(None) is None

    def check_retry_recovers() -> None:
        attempts = 0

        def succeed_on_second() -> str:
            nonlocal attempts
            attempts += 1
            if attempts == 1:
                raise RuntimeError("temporary glitch")
            return "recovered"

        assert retry_operation(succeed_on_second, 3) == (True, "recovered")

    def check_retry_exhausted() -> None:
        def always_fail() -> str:
            raise ValueError("bad upstream")

        ok, msg = retry_operation(always_fail, 2)
        assert ok is False
        assert "FAILED after 2 attempts" in msg
        assert "bad upstream" in msg

    checks = [
        ("Parse valid positive ints", check_parse_valid),
        ("Reject bool, <=0, non-numeric, None", check_parse_rejects_invalid),
        ("Retry recovers on 2nd attempt", check_retry_recovers),
        ("Retry reports failure after max_attempts", check_retry_exhausted),
    ]

    passed = 0
    for name, fn in checks:
        try:
            fn()
            print(f"[PASS] {name}")
            passed += 1
        except NotImplementedError as exc:
            print(f"[TODO] {name}: {exc}")
            print("Hint: Complete the TODOs in safe_parse_positive_int() and retry_operation(), then re-run.")
            sys.exit(1)
        except AssertionError as exc:
            print(f"[FAIL] {name}: assertion failed ({exc})")

    if passed != len(checks):
        sys.exit(1)

    print("All Lesson 08 checks passed!")
    _run_live_demo_and_playground()


if __name__ == "__main__":
    run_checks()
