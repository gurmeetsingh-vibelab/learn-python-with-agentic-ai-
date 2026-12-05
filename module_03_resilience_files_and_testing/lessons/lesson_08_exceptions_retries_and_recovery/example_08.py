"""Lesson 08 Example: Exceptions, Retries & Resilient Agent Tool Execution.

THE BIG PICTURE:
This is Step 2 of 3 in building the Resilient Log Agent (`project_resilient_log_agent`):
  - Step 1 (Lesson 07): Sandboxed `pathlib` reads & append-only `.jsonl` audit writes.
  - Step 2 (Lesson 08): Exception handling & bounded retries for flaky log tools.
  - Step 3 (Lesson 09): Structured JSON logging & deterministic `unittest` doubles.

THE PROBLEM WE ARE SOLVING:
External log APIs and file shares fail unpredictably in production, and empty log files
can trigger `ZeroDivisionError` when computing error rates. An agent must never crash
with an unhandled traceback—Part A shows `try / except / else` guarding log error-rate
math (`ZeroDivisionError`), and Part B builds `call_tool_with_retry()` to retry
transient `TimeoutError` blips while failing fast on permanent `PermissionError`.

Run this file:
    python module_03_resilience_files_and_testing/lessons/lesson_08_exceptions_retries_and_recovery/example_08.py
"""

import sys
from typing import Callable


# `float | None` is a union type hint: returns either a `float` OR `None`.
def safe_error_rate(error_count: int, total_lines: int) -> float | None:
    """Compute error ratio (`error_count / total_lines`), returning None for empty logs."""
    try:
        # Keep `try:` focused ONLY on the line that can raise `ZeroDivisionError`.
        rate = error_count / total_lines
    except ZeroDivisionError:
        return None
    else:
        # `else:` runs ONLY when `try:` finished with zero exceptions.
        return round(rate, 4)


# `Callable[[], str]` = a function taking ZERO arguments (`[]`) and returning a `str`.
def call_tool_with_retry(tool_fn: Callable[[], str], max_attempts: int = 3) -> str:
    """Execute an external log tool with bounded retries, returning an observation string."""
    last_error = ""
    for attempt in range(1, max_attempts + 1):
        try:
            output = tool_fn()
            return f"OK (attempt {attempt}): {output}"
        except TimeoutError as exc:
            # `as exc` binds the exception object so `str(exc)` reads its message.
            last_error = str(exc)
            print(f"  [Attempt {attempt}/{max_attempts}] Transient TimeoutError -> retrying...")
        except PermissionError as exc:
            # Permanent error: retrying won't grant permission -> fail fast!
            return f"TOOL_DENIED: {exc}"
    return f"TOOL_ERROR: Failed after {max_attempts} attempts ({last_error})"


def interactive_sandbox() -> None:
    """Let the learner test error-rate math and retry scenarios interactively."""
    print("\n=== INTERACTIVE SANDBOX: TEST RETRY & ERROR-RATE RECOVERY ===")
    print("Scenarios: [1] Flaky log API (recovers on 3rd try)")
    print("           [2] Down log API (always times out)")
    print("           [3] Forbidden log file (fails fast on PermissionError)")
    print("Press Enter for default ('1'), or type 'q' to quit.\n")

    while True:
        try:
            choice = input("Choose scenario [1/2/3, default=1]: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting interactive sandbox.")
            break

        if choice in {"q", "quit", "exit"}:
            print("Goodbye!")
            break
        selected = choice or "1"

        if selected == "1":
            calls = 0

            def flaky() -> str:
                nonlocal calls
                calls += 1
                if calls < 3:
                    raise TimeoutError("Log gateway timed out")
                return "error_rate=0.025 (25/1000 lines)"

            print(" ->", call_tool_with_retry(flaky, max_attempts=3))
        elif selected == "2":
            print(" ->", call_tool_with_retry(lambda: (_ for _ in ()).throw(TimeoutError("Upstream down")), max_attempts=2))
        elif selected == "3":
            print(" ->", call_tool_with_retry(lambda: (_ for _ in ()).throw(PermissionError("Missing log-read scope")), max_attempts=3))
        else:
            print(" Unknown choice. Enter 1, 2, 3, or q.")


def main() -> None:
    # ------------------------------------------------------------------
    # PART A: Exception Basics in Log Analysis (Empty Log Guard)
    # ------------------------------------------------------------------
    print("=== PART A: LOG ERROR-RATE EXCEPTION BASICS ===")
    print("25 errors / 1000 lines ->", safe_error_rate(25, 1000))
    print("0 errors / 0 lines (empty log) ->", safe_error_rate(0, 0), "\n")

    # ------------------------------------------------------------------
    # PART B: Self-Healing Tool Wrapper (Recovering from Flaky APIs)
    # ------------------------------------------------------------------
    print("=== PART B: AGENT TOOL RETRY & RECOVERY ===")
    call_count = 0

    def flaky_metrics_api() -> str:
        # `nonlocal` lets this nested function reassign `call_count` from `main()`.
        # Without `nonlocal`, `call_count += 1` would raise `UnboundLocalError`.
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

    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_sandbox()


if __name__ == "__main__":
    main()
