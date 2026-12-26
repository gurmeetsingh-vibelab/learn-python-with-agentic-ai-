"""Lesson 37 Exercise: Exceptions, Custom Errors & Retries.

Complete each # TODO section using specific except blocks, raise,
a minimal custom exception class, and a bounded retry loop.
Run this file until every check at the bottom prints [PASS]!
"""

import time


# --- Task 1: Define a custom ToolError exception ---
# TODO: Define `class ToolError(Exception):` (2 lines using `pass`)
ToolError = None


# --- Task 2: Parse a positive integer safely ---
def safe_positive_int(raw_text):
    """Return int value if valid and > 0, else return None (no crash)."""
    # TODO:
    #   Use try / except ValueError:
    #   Convert raw_text with int(). Return None if ValueError or value <= 0.
    return 0


# --- Task 3: Retry a flaky function with exponential backoff ---
def run_with_retries(action, max_attempts=3, base_delay=0.001):
    """Call action(attempt) up to max_attempts times.

    On ToolError: wait base_delay * (2 ** (attempt - 1)) between attempts.
    Return {"ok": True, "attempts": attempt, "data": result} on success.
    Return {"ok": False, "attempts": max_attempts, "error": str(exc)} if exhausted.
    """
    # TODO: Implement the retry loop catching ToolError specifically.
    return {}


def run_checks():
    print("=== Lesson 37 Exercise Checks ===")

    if ToolError is None:
        print("[TODO] Task 1: Define class ToolError(Exception): pass")
    elif issubclass(ToolError, Exception):
        print("[PASS] Task 1: ToolError is a valid Exception subclass.")
    else:
        print("[FAIL] Task 1: ToolError must inherit from Exception.")

    r1 = safe_positive_int("7")
    r2 = safe_positive_int("bad")
    r3 = safe_positive_int("-3")
    if r1 == 0 and r2 == 0 and r3 == 0:
        print("[TODO] Task 2: Implement safe_positive_int().")
    elif r1 == 7 and r2 is None and r3 is None:
        print("[PASS] Task 2: safe_positive_int handles valid, non-numeric, and negative inputs.")
    else:
        print(f"[FAIL] Task 2: got {r1!r}, {r2!r}, {r3!r}.")

    def flaky(attempt):
        if attempt < 3:
            raise ToolError(f"fail #{attempt}")
        return "recovered"

    obs = run_with_retries(flaky, max_attempts=3, base_delay=0.001)
    if obs == {}:
        print("[TODO] Task 3: Implement run_with_retries().")
    elif obs == {"ok": True, "attempts": 3, "data": "recovered"}:
        print("[PASS] Task 3: Retried ToolError and succeeded on attempt 3.")
    else:
        print(f"[FAIL] Task 3: Unexpected obs={obs!r}.")

    def always_fails(attempt):
        raise ToolError(f"down #{attempt}")

    if ToolError is not None and issubclass(ToolError, Exception):
        fail_obs = run_with_retries(always_fails, max_attempts=2, base_delay=0.001)
        if fail_obs == {}:
            print("[TODO] Task 4: Return failure dict when retries are exhausted.")
        elif fail_obs == {"ok": False, "attempts": 2, "error": "down #2"}:
            print("[PASS] Task 4: Exhausted retries returned structured error dict.")
        else:
            print(f"[FAIL] Task 4: Unexpected fail_obs={fail_obs!r}.")


if __name__ == "__main__":
    run_checks()
