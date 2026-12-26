"""Lesson 37 Example: Exceptions, Custom Errors & Retries with Backoff."""

import time


class ToolError(Exception):
    """Raised when an agent tool fails in a known, recoverable way."""


def parse_retry_limit(raw_value):
    """Demonstrate try / except / else / finally with a specific exception."""
    try:
        limit = int(raw_value)
    except ValueError:
        return {"ok": False, "error_type": "ValueError", "message": f"Invalid int: {raw_value!r}"}
    else:
        return {"ok": True, "limit": limit}
    finally:
        # Runs whether conversion succeeded or failed (ideal for cleanup notes).
        _ = raw_value


def flaky_log_fetch(attempt_number):
    """Simulate a transient error on attempts 1 and 2, succeeding on attempt 3."""
    if attempt_number < 3:
        raise ToolError(f"503 temporary outage on attempt {attempt_number}")
    return "ERROR 503 checkout resolved after failover"


def call_with_retry(func, max_attempts=3, base_delay=0.01):
    """Retry a callable with exponential backoff and return a structured observation."""
    for attempt in range(1, max_attempts + 1):
        try:
            result = func(attempt)
        except ToolError as exc:
            delay = base_delay * (2 ** (attempt - 1))
            print(f"  [Attempt {attempt}/{max_attempts}] ToolError: {exc}")
            if attempt == max_attempts:
                return {
                    "ok": False,
                    "error_type": "ToolError",
                    "attempts": attempt,
                    "message": str(exc),
                }
            print(f"    -> Backing off for {delay:.2f}s before retry...")
            time.sleep(delay)
        else:
            return {"ok": True, "attempts": attempt, "data": result}


def main():
    print("=== Lesson 37: Exceptions, Custom Errors & Retries ===")

    print("\n1) Parsing user limits safely:")
    print("  '4'   ->", parse_retry_limit("4"))
    print("  'abc' ->", parse_retry_limit("abc"))

    print("\n2) Calling flaky tool with exponential backoff:")
    observation = call_with_retry(flaky_log_fetch, max_attempts=3, base_delay=0.01)
    print("  Final observation:", observation)

    print("\n3) Exhausting retries returns error observation (no crash!):")
    fail_obs = call_with_retry(
        lambda n: (_ for _ in ()).throw(ToolError(f"timeout #{n}")),
        max_attempts=2,
        base_delay=0.01,
    )
    print("  Final observation:", fail_obs)


if __name__ == "__main__":
    main()
