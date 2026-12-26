"""Lesson 37 Solution: Exceptions, Custom Errors & Retries."""

import time


class ToolError(Exception):
    """Custom error for recoverable agent tool failures."""


def safe_positive_int(raw_text):
    """Return int value if valid and > 0, else return None (no crash)."""
    try:
        value = int(raw_text)
    except ValueError:
        return None
    else:
        return value if value > 0 else None


def run_with_retries(action, max_attempts=3, base_delay=0.001):
    """Call action(attempt) up to max_attempts times with exponential backoff."""
    for attempt in range(1, max_attempts + 1):
        try:
            result = action(attempt)
        except ToolError as exc:
            if attempt == max_attempts:
                return {"ok": False, "attempts": max_attempts, "error": str(exc)}
            delay = base_delay * (2 ** (attempt - 1))
            time.sleep(delay)
        else:
            return {"ok": True, "attempts": attempt, "data": result}


def run_checks():
    print("=== Lesson 37 Solution Checks ===")

    if issubclass(ToolError, Exception):
        print("[PASS] Task 1: ToolError is a valid Exception subclass.")
    else:
        print("[FAIL] Task 1: ToolError must inherit from Exception.")

    r1 = safe_positive_int("7")
    r2 = safe_positive_int("bad")
    r3 = safe_positive_int("-3")
    if r1 == 7 and r2 is None and r3 is None:
        print("[PASS] Task 2: safe_positive_int handles valid, non-numeric, and negative inputs.")
    else:
        print(f"[FAIL] Task 2: got {r1!r}, {r2!r}, {r3!r}.")

    def flaky(attempt):
        if attempt < 3:
            raise ToolError(f"fail #{attempt}")
        return "recovered"

    obs = run_with_retries(flaky, max_attempts=3, base_delay=0.001)
    if obs == {"ok": True, "attempts": 3, "data": "recovered"}:
        print("[PASS] Task 3: Retried ToolError and succeeded on attempt 3.")
    else:
        print(f"[FAIL] Task 3: Unexpected obs={obs!r}.")

    def always_fails(attempt):
        raise ToolError(f"down #{attempt}")

    fail_obs = run_with_retries(always_fails, max_attempts=2, base_delay=0.001)
    if fail_obs == {"ok": False, "attempts": 2, "error": "down #2"}:
        print("[PASS] Task 4: Exhausted retries returned structured error dict.")
    else:
        print(f"[FAIL] Task 4: Unexpected fail_obs={fail_obs!r}.")


if __name__ == "__main__":
    run_checks()
