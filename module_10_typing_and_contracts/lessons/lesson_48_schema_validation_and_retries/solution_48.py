# Lesson 48 Solution: Schema Validation & Retry-with-Feedback

import json
from collections.abc import Callable
from enum import StrEnum


# --- Task 1: Define a StrEnum called ToolStatus ---
class ToolStatus(StrEnum):
    OK = "ok"
    RETRY = "retry"
    ERROR = "error"


# --- Task 2: Complete ValidationError ---
class ValidationError(ValueError):
    def __init__(self, errors: list[str]) -> None:
        self.errors = list(errors)
        super().__init__("; ".join(self.errors))


# --- Task 3: Validate a tool action payload ---
def validate_action(raw: object) -> dict[str, object]:
    if not isinstance(raw, dict):
        raise ValidationError([f"Expected dict, got {type(raw).__name__}"])

    errors: list[str] = []

    tool = raw.get("tool")
    if not isinstance(tool, str) or not tool.strip():
        errors.append("tool must be a non-empty string")

    raw_status = raw.get("status")
    status: ToolStatus | None = None
    try:
        if not isinstance(raw_status, str):
            raise ValueError("not a string")
        status = ToolStatus(raw_status)
    except ValueError:
        errors.append(f"status must be one of {[s.value for s in ToolStatus]}, got {raw_status!r}")

    retries = raw.get("retries")
    if isinstance(retries, bool) or not isinstance(retries, int) or not (0 <= retries <= 5):
        errors.append(f"retries must be an int between 0 and 5, got {retries!r}")

    if errors or status is None:
        raise ValidationError(errors)

    assert isinstance(tool, str)
    assert isinstance(retries, int)
    return {"tool": tool.strip(), "status": status, "retries": retries}


# --- Task 4: Retry-with-feedback loop ---
def parse_with_feedback(
    base_prompt: str,
    llm_fn: Callable[[str], str],
    max_retries: int = 3,
) -> tuple[dict[str, object], int]:
    prompt = base_prompt
    last_error = "No attempts made"
    for attempt in range(1, max_retries + 1):
        raw_text = llm_fn(prompt)
        try:
            decoded = json.loads(raw_text)
            return validate_action(decoded), attempt
        except json.JSONDecodeError as exc:
            last_error = f"Invalid JSON: {exc.msg}"
        except ValidationError as exc:
            last_error = f"Validation error: {exc}"
        prompt = f"{base_prompt}\nFix this error and return valid JSON: {last_error}"
    raise ValidationError([f"Exhausted {max_retries} retries: {last_error}"])


# ================= CHECKS (do not edit below) =================
print("=== Lesson 48 Exercise Checks ===")

if ToolStatus("ok") == "ok" and ToolStatus("retry") == "retry" and ToolStatus("error") == "error":
    print("[PASS] Task 1: ToolStatus StrEnum values match.")
else:
    print("[FAIL] Task 1: ToolStatus values do not match.")

err = ValidationError(["bad tool", "bad retries"])
if err.errors == ["bad tool", "bad retries"] and "bad tool" in str(err):
    print("[PASS] Task 2: ValidationError stores .errors and formats message.")
else:
    print(f"[TODO] Task 2: ValidationError got errors={err.errors!r}, str={str(err)!r}.")

valid = validate_action({"tool": " search ", "status": "ok", "retries": 1})
bad_raised = False
bool_blocked = False
try:
    validate_action({"tool": "", "status": "nope", "retries": 9})
except ValidationError as exc:
    bad_raised = len(exc.errors) == 3
try:
    validate_action({"tool": "search", "status": "ok", "retries": True})
except ValidationError:
    bool_blocked = True
if valid == {"tool": "search", "status": ToolStatus.OK, "retries": 1} and bad_raised and bool_blocked:
    print("[PASS] Task 3: validate_action validates all fields and rejects bool/invalid values.")
else:
    print(f"[FAIL] Task 3: valid={valid!r}, bad_raised={bad_raised}, bool_blocked={bool_blocked}.")

prompts_seen: list[str] = []
replies = iter([
    "{broken",
    json.dumps({"tool": "calc", "status": "bad", "retries": 0}),
    json.dumps({"tool": "calc", "status": "ok", "retries": 1}),
])

def _scripted(prompt: str) -> str:
    prompts_seen.append(prompt)
    return next(replies)

payload, attempts = parse_with_feedback("Run calc", _scripted, max_retries=3)
if (
    attempts == 3
    and payload == {"tool": "calc", "status": ToolStatus.OK, "retries": 1}
    and len(prompts_seen) == 3
    and "bad" in prompts_seen[2]
):
    print("[PASS] Task 4: parse_with_feedback sent error feedback and recovered on attempt 3.")
else:
    print(f"[FAIL] Task 4: payload={payload!r}, attempts={attempts}, prompts_seen={prompts_seen!r}.")
