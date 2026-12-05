"""Lesson 12 Example: Runtime Schema Validation & LLM Self-Correction Loop.

WHAT WE ARE BUILDING:
1. Part A proves why static type hints (`Literal[...]`) do NOT enforce rules at runtime,
   demonstrates Python's `bool`-as-`int` trap (`isinstance(True, int) == True`), and
   shows how explicit runtime validators catch invalid enum values cleanly.
2. Part B runs a bounded LLM self-correction loop that catches `JSONDecodeError` /
   `ValueError` and feeds the exact validation error back into the next turn.

WHY IT MATTERS:
LLMs occasionally emit malformed JSON, out-of-range numbers (`confidence: 1.8`), or
unsupported enum strings (`action: "delete_all"`). Runtime validation gates catch
those mistakes before any tool executes and let the model repair its own output.

HOW IT WORKS:
- `json.loads()` parses raw text into Python dicts/lists/primitives.
- `isinstance(confidence, bool)` runs BEFORE `isinstance(confidence, (int, float))`
  so `True` is never silently converted into `1.0`.
- `enumerate(..., start=1)` numbers retry attempts from 1, and `{feedback!r}` prints
  the exact string (including quotes around `''`) for clear debugging.

Run this file:
    python module_04_oop_typing_and_contracts/lessons/lesson_12_typing_and_schema_validation/example_12.py
"""

import json
from dataclasses import dataclass
from typing import Literal


@dataclass
class TicketDecision:
    """Validated triage decision produced by an LLM."""

    # `Literal[...]` tells static type checkers (mypy/pyright) that `action` may
    # only be one of these two exact strings — Python does NOT check this at runtime!
    action: Literal["auto_resolve", "escalate"]
    confidence: float
    summary: str


def validate_decision(raw_json: str) -> TicketDecision:
    """Parse JSON and enforce strict field, enum, and range rules at runtime."""
    # `json.loads` converts a JSON string into Python dicts/lists/primitives
    # (or raises `json.JSONDecodeError` if the JSON syntax itself is broken).
    data = json.loads(raw_json)
    if not isinstance(data, dict):
        raise ValueError("Output must be a JSON object")

    action = data.get("action")
    if action not in ("auto_resolve", "escalate"):
        raise ValueError("Field 'action' must be 'auto_resolve' or 'escalate'")

    confidence = data.get("confidence")
    # CRITICAL TRAP: `bool` subclasses `int` in Python (`isinstance(True, int)` is True!).
    # Always reject `bool` BEFORE checking `isinstance(..., (int, float))`.
    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)):
        raise ValueError("Field 'confidence' must be a number")
    # Chained comparison checks lower AND upper bounds in one readable expression.
    if not (0.0 <= float(confidence) <= 1.0):
        raise ValueError("Field 'confidence' must be between 0.0 and 1.0")

    summary = data.get("summary")
    # `.strip()` ensures whitespace-only strings like `"   "` are rejected as empty.
    if not isinstance(summary, str) or not summary.strip():
        raise ValueError("Field 'summary' must be a non-empty string")

    return TicketDecision(action=action, confidence=float(confidence), summary=summary.strip())


def main() -> None:
    # ------------------------------------------------------------------
    # PART A: Simple Runtime Validation Basics
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE VALIDATION BASICS ===")
    print("Is True an int in Python?", isinstance(True, int))
    try:
        validate_decision('{"action": "delete_all", "confidence": 0.9, "summary": "oops"}')
    except ValueError as err:
        print("Caught bad enum cleanly:", err, "\n")

    # ------------------------------------------------------------------
    # PART B: Self-Correction Loop on Invalid LLM Output
    # ------------------------------------------------------------------
    print("=== PART B: SCHEMA SELF-CORRECTION LOOP ===")
    # Attempt 1 has confidence=1.8 (out of range!); Attempt 2 fixes it after feedback
    simulated_llm_outputs = [
        '{"action": "escalate", "confidence": 1.8, "summary": "Enterprise API down"}',
        '{"action": "escalate", "confidence": 0.91, "summary": "Enterprise API down"}',
    ]

    feedback = ""
    # `enumerate(..., start=1)` yields 1-based attempt numbers alongside each output.
    for attempt, raw_output in enumerate(simulated_llm_outputs, start=1):
        # `{feedback!r}` formats `feedback` with `repr()` so quotes show clearly.
        print(f"[Attempt {attempt}] Raw LLM output (feedback={feedback!r}): {raw_output}")
        try:
            decision = validate_decision(raw_output)
            print("Validated TicketDecision:", decision)
            break
        except (json.JSONDecodeError, ValueError) as err:
            feedback = f"Validation error: {err}"
            print(f"  -> Rejected! Sending feedback to LLM: {feedback}")


if __name__ == "__main__":
    main()
