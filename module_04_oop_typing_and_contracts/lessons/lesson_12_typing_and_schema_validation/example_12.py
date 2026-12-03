"""Lesson 12 Example: Runtime Schema Validation & LLM Self-Correction Loop.

Run this file:
    python module_04_oop_typing_and_contracts/lessons/lesson_12_typing_and_schema_validation/example_12.py
"""

import json
from dataclasses import dataclass
from typing import Literal


@dataclass
class TicketDecision:
    action: Literal["auto_resolve", "escalate"]
    confidence: float
    summary: str


def validate_decision(raw_json: str) -> TicketDecision:
    """Parse JSON and enforce strict field, enum, and range rules."""
    data = json.loads(raw_json)  # Raises JSONDecodeError on broken JSON
    if not isinstance(data, dict):
        raise ValueError("Output must be a JSON object")

    action = data.get("action")
    if action not in ("auto_resolve", "escalate"):
        raise ValueError("Field 'action' must be 'auto_resolve' or 'escalate'")

    confidence = data.get("confidence")
    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)):
        raise ValueError("Field 'confidence' must be a number")
    if not (0.0 <= float(confidence) <= 1.0):
        raise ValueError("Field 'confidence' must be between 0.0 and 1.0")

    summary = data.get("summary")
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
    for attempt, raw_output in enumerate(simulated_llm_outputs, start=1):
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
