# Lesson 48 Exercise: Schema Validation & Retry-with-Feedback
# Complete each # TODO item using StrEnum, ValidationError, and a feedback retry loop.
# Run this file until every check at the bottom prints [PASS]!

import json
from enum import StrEnum


# --- Task 1: Define a StrEnum called ToolStatus ---
# TODO: Inherit from StrEnum with members OK = "ok", RETRY = "retry", ERROR = "error"
class ToolStatus(StrEnum):
    pass


# --- Task 2: Complete ValidationError ---
# TODO: Store self.errors (list[str]) and pass "; ".join(errors) to super().__init__(...)
class ValidationError(ValueError):
    def __init__(self, errors: list[str]) -> None:
        self.errors = []
        super().__init__("")


# --- Task 3: Validate a tool action payload ---
# TODO: Check that raw is a dict with:
#   - "tool": non-empty str
#   - "status": valid ToolStatus value ("ok", "retry", "error")
#   - "retries": int (NOT bool!) >= 0 and <= 5
# Collect ALL errors into a list; raise ValidationError(errors) if any failed.
# Otherwise return {"tool": tool.strip(), "status": ToolStatus(status), "retries": retries}.
def validate_action(raw: object) -> dict[str, object] | None:
    return None


# --- Task 4: Retry-with-feedback loop ---
# TODO: Loop up to max_retries times calling llm_fn(prompt).
# Parse JSON with json.loads, validate with validate_action.
# On json.JSONDecodeError or ValidationError, append the error text to prompt and retry.
# Return (validated_dict, attempt_number) on success, or raise ValidationError after exhaustion.
def parse_with_feedback(base_prompt: str, llm_fn, max_retries: int = 3):
    return None


# ================= CHECKS (do not edit below) =================
print("=== Lesson 48 Exercise Checks ===")

# Task 1
try:
    if ToolStatus("ok") == "ok" and ToolStatus("retry") == "retry" and ToolStatus("error") == "error":
        print("[PASS] Task 1: ToolStatus StrEnum values match.")
    else:
        print("[FAIL] Task 1: ToolStatus values do not match.")
except Exception:
    print("[TODO] Task 1: define OK='ok', RETRY='retry', ERROR='error' in ToolStatus.")

# Task 2
err = ValidationError(["bad tool", "bad retries"])
if err.errors == ["bad tool", "bad retries"] and "bad tool" in str(err):
    print("[PASS] Task 2: ValidationError stores .errors and formats message.")
else:
    print(f"[TODO] Task 2: ValidationError got errors={err.errors!r}, str={str(err)!r}.")

# Task 3
valid = validate_action({"tool": " search ", "status": "ok", "retries": 1})
if valid is None:
    print("[TODO] Task 3: validate_action returned None.")
else:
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

# Task 4
prompts_seen: list[str] = []
replies = iter([
    "{broken",
    json.dumps({"tool": "calc", "status": "bad", "retries": 0}),
    json.dumps({"tool": "calc", "status": "ok", "retries": 1}),
])

def _scripted(prompt: str) -> str:
    prompts_seen.append(prompt)
    return next(replies)

res = parse_with_feedback("Run calc", _scripted, max_retries=3)
if res is None:
    print("[TODO] Task 4: parse_with_feedback returned None.")
else:
    payload, attempts = res
    if (
        attempts == 3
        and payload == {"tool": "calc", "status": ToolStatus.OK, "retries": 1}
        and len(prompts_seen) == 3
        and "bad" in prompts_seen[2]
    ):
        print("[PASS] Task 4: parse_with_feedback sent error feedback and recovered on attempt 3.")
    else:
        print(f"[FAIL] Task 4: res={res!r}, prompts_seen={prompts_seen!r}.")
