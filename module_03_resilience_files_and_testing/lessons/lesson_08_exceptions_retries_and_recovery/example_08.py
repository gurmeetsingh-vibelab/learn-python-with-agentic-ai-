"""Lesson 08 Example: Exceptions & Retries -> Resilient Agent Tool Execution.

What this script demonstrates:
- Part A: `try / except / else` safe division returning `float | None`.
- Part B: Selective retry wrapper (`Callable[[], str]`) retrying transient `TimeoutError`
          while failing fast on permanent `PermissionError`, plus `nonlocal` state.

Run this file:
    python module_03_resilience_files_and_testing/lessons/lesson_08_exceptions_retries_and_recovery/example_08.py
"""

from typing import Callable


# `float | None` is a union type hint: returns a `float` OR `None`.
def safe_divide(a: float, b: float) -> float | None:
    """Divide `a` by `b`, returning None cleanly if `b == 0`."""
    try:
        result = a / b
    except ZeroDivisionError:
        return None
    else:
        # `else:` runs ONLY when `try:` succeeded with no exception.
        return result


# `Callable[[], str]` = a function taking ZERO arguments `[]` and returning a `str`.
def call_tool_with_retry(tool_fn: Callable[[], str], max_attempts: int = 3) -> str:
    """Execute an external tool with bounded retries, returning an observation string."""
    last_error = ""
    for attempt in range(1, max_attempts + 1):
        try:
            output = tool_fn()
            return f"OK (attempt {attempt}): {output}"
        except TimeoutError as exc:
            # `as exc` captures the exception object so `str(exc)` reads its message.
            last_error = str(exc)
            print(f"  [Attempt {attempt}/{max_attempts}] Transient TimeoutError -> retrying...")
        except PermissionError as exc:
            # Permanent error: retrying won't grant permission -> fail fast!
            return f"TOOL_DENIED: {exc}"
    return f"TOOL_ERROR: Failed after {max_attempts} attempts ({last_error})"


def main() -> None:
    # ------------------------------------------------------------------
    # PART A: Simple Python Exception Basics
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE TRY / EXCEPT BASICS ===")
    print("10 / 2 =", safe_divide(10, 2))
    print("10 / 0 =", safe_divide(10, 0), "\n")

    # ------------------------------------------------------------------
    # PART B: Self-Healing Tool Wrapper (Recovering from Flaky APIs)
    # ------------------------------------------------------------------
    print("=== PART B: AGENT TOOL RETRY & RECOVERY ===")
    call_count = 0

    def flaky_metrics_api() -> str:
        # `nonlocal` lets this nested function update `call_count` from `main()`.
        nonlocal call_count
        call_count += 1
        if call_count < 3:
            raise TimeoutError("Metrics gateway timed out")
        return "cpu=42%, error_rate=0.1%"

    def always_failing_api() -> str:
        raise TimeoutError("Upstream unreachable")

    def forbidden_api() -> str:
        raise PermissionError("Missing admin scope")

    print("1. Flaky API:", call_tool_with_retry(flaky_metrics_api, max_attempts=3))
    print("2. Down API :", call_tool_with_retry(always_failing_api, max_attempts=2))
    print("3. Auth Err :", call_tool_with_retry(forbidden_api, max_attempts=3))


if __name__ == "__main__":
    main()
