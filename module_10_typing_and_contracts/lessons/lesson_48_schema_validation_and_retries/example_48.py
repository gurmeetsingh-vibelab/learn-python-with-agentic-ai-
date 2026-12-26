# Lesson 48 Example: Schema Validation, StrEnum & Retry-with-Feedback
# 100% Python 3.11+ stdlib — validates LLM JSON outputs and feeds exact errors back to self-correct.

import json
from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum


# --- 1. Enum Contract (StrEnum added in Python 3.11) ---
class Priority(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


# --- 2. Structured ValidationError & Validated Schema ---
class ValidationError(ValueError):
    """Raised when an untrusted dict/JSON payload violates the expected schema."""

    def __init__(self, errors: list[str]) -> None:
        self.errors = errors
        super().__init__("; ".join(errors))


@dataclass(frozen=True)
class TicketDecision:
    action: str
    priority: Priority
    summary: str
    confidence: float


# --- 3. Runtime Schema Validator ---
ALLOWED_ACTIONS = {"respond", "escalate", "close"}


def validate_ticket_decision(raw: object) -> TicketDecision:
    """Validate an untrusted decoded JSON value and return a typed TicketDecision."""
    if not isinstance(raw, dict):
        raise ValidationError([f"Expected JSON object (dict), got {type(raw).__name__}"])

    errors: list[str] = []

    action = raw.get("action")
    if not isinstance(action, str) or action not in ALLOWED_ACTIONS:
        errors.append(f"action must be one of {sorted(ALLOWED_ACTIONS)}, got {action!r}")

    raw_priority = raw.get("priority")
    priority: Priority | None = None
    try:
        if not isinstance(raw_priority, str):
            raise ValueError("not a string")
        priority = Priority(raw_priority.lower())
    except ValueError:
        valid = [p.value for p in Priority]
        errors.append(f"priority must be one of {valid}, got {raw_priority!r}")

    summary = raw.get("summary")
    if not isinstance(summary, str) or len(summary.strip()) < 5:
        errors.append("summary must be a non-empty string with at least 5 characters")

    confidence = raw.get("confidence")
    if (
        isinstance(confidence, bool)
        or not isinstance(confidence, (int, float))
        or not (0.0 <= float(confidence) <= 1.0)
    ):
        errors.append(f"confidence must be a float between 0.0 and 1.0, got {confidence!r}")

    if errors or priority is None:
        raise ValidationError(errors)

    assert isinstance(action, str)
    assert isinstance(summary, str)
    assert isinstance(confidence, (int, float))
    return TicketDecision(
        action=action,
        priority=priority,
        summary=summary.strip(),
        confidence=float(confidence),
    )


# --- 4. Retry-with-Error-Feedback Loop ---
def call_and_validate(
    base_prompt: str,
    llm_fn: Callable[[str], str],
    max_retries: int = 3,
) -> tuple[TicketDecision, int]:
    """Call llm_fn, validate JSON, and append exact error feedback on failure."""
    prompt = base_prompt
    last_error = "No attempts made"

    for attempt in range(1, max_retries + 1):
        raw_text = llm_fn(prompt)
        print(f"  [Attempt {attempt}] Raw LLM output: {raw_text}")
        try:
            payload = json.loads(raw_text)
            decision = validate_ticket_decision(payload)
            return decision, attempt
        except json.JSONDecodeError as exc:
            last_error = f"Invalid JSON: {exc.msg} at pos {exc.pos}"
        except ValidationError as exc:
            last_error = f"Schema validation failed: {exc}"

        print(f"  [Attempt {attempt}] Feedback sent back -> {last_error}")
        prompt = (
            f"{base_prompt}\n"
            f"Previous output was rejected: {last_error}\n"
            "Fix every listed field and return valid JSON only."
        )

    raise ValidationError([f"Exhausted {max_retries} attempts. Last error: {last_error}"])


def main() -> None:
    print("=== Lesson 48: Schema Validation & Retry-with-Feedback ===")

    scripted_outputs = [
        "{not valid json",
        json.dumps({"action": "delete_all", "priority": "urgent", "summary": "hi", "confidence": 1.5}),
        json.dumps({"action": "escalate", "priority": "high", "summary": "Checkout API returning 503", "confidence": 0.92}),
    ]
    call_index = 0

    def flaky_llm(prompt: str) -> str:
        nonlocal call_index
        reply = scripted_outputs[call_index]
        call_index += 1
        return reply

    decision, attempts = call_and_validate("Classify outage ticket #404", flaky_llm, max_retries=3)
    print(f"Validated on attempt {attempts}: {decision}")
    print(f"Priority value: {decision.priority.value} (is str? {isinstance(decision.priority, str)})")


if __name__ == "__main__":
    main()
