"""Lesson 09 Example: Structured Logging & Deterministic Agent Testing.

WHAT WE ARE BUILDING:
A two-part demonstration of production observability and deterministic testing:
  - Part A: Configuring Python's `logging` module (`basicConfig`, severity levels,
            format specifiers, and named loggers).
  - Part B: Emitting JSON-formatted audit events (`json.dumps`), capturing exception
            class names (`type(exc).__name__`), and testing with injected fake tools.

WHY IT MATTERS:
Plain `print()` statements lack timestamps, severity filtering, and machine-readable
structure. Structured JSON logs let monitoring systems track tool errors, while
dependency-injected fake tools let unit tests verify error recovery offline in milliseconds.

HOW IT WORKS:
1. `logging.basicConfig(level=logging.INFO, format=...)` sets the global log threshold
   and message template (writing to `stderr` by default).
2. `log_agent_event()` packs step metadata into a dict and serializes it with `json.dumps()`.
3. `run_agent_step()` wraps `tool_fn()` in `try / except Exception as exc`, using
   `type(exc).__name__` so the exact error class is preserved in both logs and observations.

Run this file:
    python module_03_resilience_files_and_testing/lessons/lesson_09_structured_logging_and_unit_testing/example_09.py
"""

import json
import logging
from typing import Callable


# Configure logging once at startup:
# - `level=logging.INFO` shows INFO, WARNING, ERROR, CRITICAL (and hides DEBUG).
# - `%(asctime)s`, `%(levelname)s`, `%(message)s` insert timestamp, level, and message strings.
# - Note: `logging` writes to `stderr`, while `print()` writes to `stdout`, so terminal
#   buffering may group `logging` lines and `print()` lines slightly separately.
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger("agent_audit")


def log_agent_event(step: int, tool: str, status: str, detail: str) -> str:
    """Serialize an agent step event as JSON (safe quoting!) and log it."""
    payload = {"step": step, "tool": tool, "status": status, "detail": detail}
    # Always use `json.dumps(payload)` instead of f-strings so quotes/newlines are escaped safely.
    encoded = json.dumps(payload)
    if status == "error":
        logger.warning(encoded)
    else:
        logger.info(encoded)
    return encoded


def run_agent_step(step: int, tool_name: str, tool_fn: Callable[[], str]) -> str:
    """Execute one agent step via dependency-injected `tool_fn` with structured audit logging."""
    try:
        result = tool_fn()
        log_agent_event(step, tool_name, "ok", result)
        return result
    except Exception as exc:
        # `type(exc).__name__` preserves the error class name (e.g. 'ConnectionError'),
        # not just the message string.
        err_msg = f"{type(exc).__name__}: {exc}"
        log_agent_event(step, tool_name, "error", err_msg)
        return f"OBSERVATION_ERROR: {err_msg}"


def main() -> None:
    # ------------------------------------------------------------------
    # PART A: Simple Python Logging Basics
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE LOGGING BASICS ===")
    logger.info("Agent runtime initialized.")
    logger.warning("Low remaining token budget (15%).")
    print()

    # ------------------------------------------------------------------
    # PART B: JSON Audit Logs & Testing with Fake Tools
    # ------------------------------------------------------------------
    print("=== PART B: STRUCTURED LOGGING + FAKE TOOL TEST ===")

    # Test doubles (fakes): deterministic replacements for real DB / network APIs.
    def fake_healthy_tool() -> str:
        return "200 OK"

    def fake_failing_tool() -> str:
        raise ConnectionError("DB socket closed")

    obs1 = run_agent_step(1, "check_health", fake_healthy_tool)
    obs2 = run_agent_step(2, "query_db", fake_failing_tool)

    # Simple inline assertions (the same idea as `unittest.TestCase`).
    assert obs1 == "200 OK"
    assert obs2 == "OBSERVATION_ERROR: ConnectionError: DB socket closed"
    print("Inline deterministic test checks passed!")


if __name__ == "__main__":
    main()
