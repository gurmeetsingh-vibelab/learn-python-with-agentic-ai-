"""Lesson 09 Example: Structured Logging & Deterministic Agent Testing.

THE BIG PICTURE:
This is Step 3 of 3 in building the Resilient Log Agent (`project_resilient_log_agent`):
  - Step 1 (Lesson 07): Sandboxed `pathlib` reads & append-only `.jsonl` audit writes.
  - Step 2 (Lesson 08): Exception handling & bounded retries for flaky log tools.
  - Step 3 (Lesson 09): Structured JSON logging & deterministic `unittest` doubles.

THE PROBLEM WE ARE SOLVING:
Plain `print()` statements lack timestamps, severity filtering, and machine-readable
structure. Part A configures Python's `logging` module for log-agent lifecycle events,
and Part B emits JSON-formatted audit events (`json.dumps`) while testing error recovery
offline in milliseconds using dependency-injected fake log tools.

Run this file:
    python module_03_resilience_files_and_testing/lessons/lesson_09_structured_logging_and_unit_testing/example_09.py
"""

import json
import logging
import sys
from typing import Callable


# Configure logging once at startup:
# - `level=logging.INFO` shows INFO, WARNING, ERROR, CRITICAL (and hides DEBUG).
# - `%(asctime)s`, `%(levelname)s`, `%(message)s` insert timestamp, level, and message strings.
# - Note: `logging` writes to `stderr`, while `print()` writes to `stdout`, so terminal
#   buffering may group `logging` lines and `print()` lines slightly separately.
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger("log_agent_audit")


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


def interactive_sandbox() -> None:
    """Let the learner run simulated agent steps with custom tool outcomes."""
    print("\n=== INTERACTIVE SANDBOX: STRUCTURED AUDIT STEP RUNNER ===")
    print("Modes: [1] Healthy log scan   [2] Failing DB/log query")
    print("Press Enter for default ('1'), or type 'q' to quit.\n")
    step = 3

    while True:
        try:
            choice = input("Choose mode [1/2, default=1]: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting interactive sandbox.")
            break

        if choice in {"q", "quit", "exit"}:
            print("Goodbye!")
            break
        selected = choice or "1"

        if selected == "1":
            obs = run_agent_step(step, "scan_logs", lambda: "0 critical errors found")
            print(" -> Observation:", obs)
        elif selected == "2":
            obs = run_agent_step(
                step,
                "fetch_remote_log",
                lambda: (_ for _ in ()).throw(ConnectionError("Log store socket closed")),
            )
            print(" -> Observation:", obs)
        else:
            print(" Unknown choice. Enter 1, 2, or q.")
            continue
        step += 1


def main() -> None:
    # ------------------------------------------------------------------
    # PART A: Python Logging Basics for the Log Agent
    # ------------------------------------------------------------------
    print("=== PART A: LOG-AGENT LOGGING BASICS ===")
    logger.info("Resilient Log Agent initialized (sandbox ready).")
    logger.warning("Log rotation threshold reached (85% disk usage).")
    print()

    # ------------------------------------------------------------------
    # PART B: JSON Audit Logs & Testing with Fake Tools
    # ------------------------------------------------------------------
    print("=== PART B: STRUCTURED LOGGING + FAKE TOOL TEST ===")

    # Test doubles (fakes): deterministic replacements for real DB / network APIs.
    def fake_healthy_log_reader() -> str:
        return "200 OK (120 lines scanned)"

    def fake_failing_log_reader() -> str:
        raise ConnectionError("DB socket closed")

    obs1 = run_agent_step(1, "read_app_log", fake_healthy_log_reader)
    obs2 = run_agent_step(2, "query_log_db", fake_failing_log_reader)

    # Simple inline assertions (the same idea as `unittest.TestCase`).
    assert obs1 == "200 OK (120 lines scanned)"
    assert obs2 == "OBSERVATION_ERROR: ConnectionError: DB socket closed"
    print("Inline deterministic test checks passed!")

    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_sandbox()


if __name__ == "__main__":
    main()
