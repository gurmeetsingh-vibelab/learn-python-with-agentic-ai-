"""Lesson 09 Example: Structured Logging & Deterministic Agent Testing.

Run this file:
    python module_03_resilience_files_and_testing/lessons/lesson_09_structured_logging_and_unit_testing/example_09.py
"""

import json
import logging
from typing import Callable


logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger("agent_audit")


def log_agent_event(step: int, tool: str, status: str, detail: str) -> str:
    """Serialize an agent step event as JSON and log it."""
    payload = {"step": step, "tool": tool, "status": status, "detail": detail}
    encoded = json.dumps(payload)
    if status == "error":
        logger.warning(encoded)
    else:
        logger.info(encoded)
    return encoded


def run_agent_step(step: int, tool_name: str, tool_fn: Callable[[], str]) -> str:
    """Execute one agent step with structured logging and safe error capture."""
    try:
        result = tool_fn()
        log_agent_event(step, tool_name, "ok", result)
        return result
    except Exception as exc:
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

    def fake_healthy_tool() -> str:
        return "200 OK"

    def fake_failing_tool() -> str:
        raise ConnectionError("DB socket closed")

    obs1 = run_agent_step(1, "check_health", fake_healthy_tool)
    obs2 = run_agent_step(2, "query_db", fake_failing_tool)

    # Simple inline verification (just like unittest assertions!)
    assert obs1 == "200 OK"
    assert obs2 == "OBSERVATION_ERROR: ConnectionError: DB socket closed"
    print("Inline deterministic test checks passed!")


if __name__ == "__main__":
    main()
