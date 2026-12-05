"""Lesson 12 Example: Runtime Schema Validation & LLM Self-Correction Loop.

THE BIG PICTURE:
This lesson is Step 3 of 3 toward building the Typed Agent SDK in
`project_typed_agent_sdk`. After `@dataclass` state models (Step 1) and
swappable `Protocol` providers (Step 2), you now add a runtime validation gate
that catches bad LLM JSON before any tool executes.

THE PROBLEM WE ARE SOLVING:
Static type hints (`Literal[...]`) are NOT checked by Python at runtime, and
LLMs occasionally emit malformed JSON, out-of-range numbers (`confidence: 1.8`),
or `bool` values (`True`) that pass `isinstance(..., int)`. Runtime validators
block bad payloads and feed the exact error back so the LLM can self-correct.

Run this file:
    python module_04_oop_typing_and_contracts/lessons/lesson_12_typing_and_schema_validation/example_12.py
"""

from dataclasses import dataclass
import json
import sys
from typing import Literal


@dataclass
class TicketDecision:
    """Validated triage decision produced by an LLM."""

    # `Literal[...]` tells static type checkers (mypy/pyright) that `action` may
    # only be one of these two strings — Python does NOT enforce this at runtime!
    action: Literal["auto_resolve", "escalate"]
    confidence: float
    summary: str


def validate_decision(raw_json: str) -> TicketDecision:
    """Parse JSON and enforce strict field, enum, and range rules at runtime."""
    # `json.loads` converts JSON text into Python objects (or raises JSONDecodeError).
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


def interactive_sandbox() -> None:
    """Let the learner test raw JSON strings against `validate_decision`."""
    print("\n--- Interactive Sandbox (Lesson 12) ---")
    print("Test raw JSON against validate_decision() (Enter=default, q=quit).")
    default_json = '{"action": "escalate", "confidence": 0.85, "summary": "DB timeout"}'
    while True:
        try:
            raw = input(f"JSON [{default_json}]: ").strip()
            if raw.lower() == "q":
                break
            raw = raw or default_json
        except (EOFError, KeyboardInterrupt):
            print()
            break

        try:
            decision = validate_decision(raw)
            print("  [VALID]", decision)
        except (json.JSONDecodeError, ValueError) as err:
            print(f"  [REJECTED] {err}")


def main() -> None:
    # ------------------------------------------------------------------
    # PART A: Runtime Validation Basics & the `bool`-as-`int` Trap
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE VALIDATION BASICS ===")
    print("Is True an int in Python?", isinstance(True, int))
    try:
        validate_decision('{"action": "delete_all", "confidence": 0.9, "summary": "oops"}')
    except ValueError as err:
        print("Caught bad enum cleanly:", err, "\n")

    # ------------------------------------------------------------------
    # PART B: Bounded Self-Correction Loop on Invalid LLM Output
    # ------------------------------------------------------------------
    print("=== PART B: SCHEMA SELF-CORRECTION LOOP ===")
    # Attempt 1 has confidence=1.8 (out of range!); Attempt 2 fixes it after feedback.
    simulated_llm_outputs = [
        '{"action": "escalate", "confidence": 1.8, "summary": "Enterprise API down"}',
        '{"action": "escalate", "confidence": 0.91, "summary": "Enterprise API down"}',
    ]

    feedback = ""
    # `enumerate(..., start=1)` numbers retry attempts from 1; `{feedback!r}` shows quotes.
    for attempt, raw_output in enumerate(simulated_llm_outputs, start=1):
        print(f"[Attempt {attempt}] Raw LLM output (feedback={feedback!r}): {raw_output}")
        try:
            decision = validate_decision(raw_output)
            print("Validated TicketDecision:", decision)
            break
        except (json.JSONDecodeError, ValueError) as err:
            feedback = f"Validation error: {err}"
            print(f"  -> Rejected! Sending feedback to LLM: {feedback}")

    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_sandbox()


if __name__ == "__main__":
    main()
