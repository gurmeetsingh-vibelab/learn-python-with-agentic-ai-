"""Lesson 12 Exercise: Validate Structured Refund Tool Arguments.

WHAT YOU ARE BUILDING:
`validate_refund_request(payload)` — a runtime schema validator for a billing refund tool
that checks types, rejects `bool` values disguised as numbers, enforces `0.0 < amount <= 500.0`,
validates allowed enum strings, and normalizes whitespace.

WHY IT MATTERS:
If an LLM outputs `{"amount_usd": true}`, forgetting `isinstance(amount, bool)` lets
`float(True)` silently issue a `$1.00` refund! Strict runtime gates prevent bad tool calls.

HOW THE TESTS WORK:
`run_checks()` tests one valid input (checking `" ORD-101 "` trims to `"ORD-101"` and
`49` normalizes to `49.0`) plus 5 invalid cases (whitespace-only `order_id`, `True` for
`amount_usd`, `650` over limit, `0` non-positive, and `"changed_mind"` invalid enum).

HOW TO SOLVE:
1. Replace `raise NotImplementedError(...)` inside `validate_refund_request`
   with your validation logic.
2. Run this file to verify:
       python module_04_oop_typing_and_contracts/lessons/lesson_12_typing_and_schema_validation/exercise_12.py
"""


def validate_refund_request(payload: dict[str, object]) -> tuple[bool, dict[str, object] | str]:
    """Validate a refund tool argument dictionary.

    Rules (check in order and return `(False, "<reason>")` on the first failure):
    1. `order_id`: must be a `str` whose `.strip()` is non-empty (`clean_id`).
    2. `amount_usd`: must be `int` or `float` (NOT `bool`!), strictly `> 0` and `<= 500.0`.
    3. `reason`: must be one of `{"duplicate_charge", "damaged_item", "cancelled"}`.

    Returns:
    - `(True, {"order_id": clean_id, "amount_usd": float(amount), "reason": reason})` if valid
    - `(False, "<descriptive error message>")` if any rule fails

    Worked Examples:
    - `validate_refund_request({"order_id": " ORD-101 ", "amount_usd": 49, "reason": "duplicate_charge"})`
      -> `(True, {"order_id": "ORD-101", "amount_usd": 49.0, "reason": "duplicate_charge"})`
    - `validate_refund_request({"order_id": "ORD-1", "amount_usd": True, "reason": "cancelled"})`
      -> `(False, "Field 'amount_usd' must be a number, not bool")`

    Step-by-step hints:
    1. Read `order_id = payload.get("order_id")`:
       check `if not isinstance(order_id, str) or not order_id.strip():` -> return `(False, "...")`.
       Save `clean_id = order_id.strip()`.
    2. Read `amount = payload.get("amount_usd")`:
       check `if isinstance(amount, bool) or not isinstance(amount, (int, float)):` -> return `(False, "...")`.
       Check `amount_val = float(amount)` satisfies `0.0 < amount_val <= 500.0`.
    3. Read `reason = payload.get("reason")`:
       check `if reason not in {"duplicate_charge", "damaged_item", "cancelled"}:` -> return `(False, "...")`.
    4. Return `(True, {"order_id": clean_id, "amount_usd": amount_val, "reason": reason})`.
    """
    # TODO: Implement validate_refund_request
    raise NotImplementedError("Implement validate_refund_request()")


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    ok, res = validate_refund_request(
        {"order_id": " ORD-101 ", "amount_usd": 49, "reason": "duplicate_charge"}
    )
    # Valid input returns (True, normalized_dict) with trimmed order_id & float amount
    assert ok is True
    assert res == {"order_id": "ORD-101", "amount_usd": 49.0, "reason": "duplicate_charge"}

    # Each bad case tests a different runtime validation guard:
    # 1) whitespace-only order_id, 2) bool-as-int trap (`True`),
    # 3) amount > 500.0, 4) amount <= 0, 5) unsupported enum value
    bad_cases = [
        {"order_id": "   ", "amount_usd": 10, "reason": "cancelled"},
        {"order_id": "ORD-1", "amount_usd": True, "reason": "cancelled"},
        {"order_id": "ORD-1", "amount_usd": 650, "reason": "cancelled"},
        {"order_id": "ORD-1", "amount_usd": 0, "reason": "cancelled"},
        {"order_id": "ORD-1", "amount_usd": 20, "reason": "changed_mind"},
    ]
    for case in bad_cases:
        ok, err = validate_refund_request(case)
        assert ok is False, f"Expected failure for {case}"
        assert isinstance(err, str) and len(err) > 0
    print("All Lesson 12 checks passed!")


if __name__ == "__main__":
    run_checks()
