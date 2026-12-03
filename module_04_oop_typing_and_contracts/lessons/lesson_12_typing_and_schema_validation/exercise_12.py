"""Lesson 12 Exercise: Validate Structured Refund Tool Arguments.

Goal:
Practice writing a runtime schema validator that checks dictionary keys, types
(remembering `bool` is a subclass of `int`!), numeric bounds, and allowed enum values.

How to solve:
1. Complete `validate_refund_request`.
2. Run this file to verify:
       python module_04_oop_typing_and_contracts/lessons/lesson_12_typing_and_schema_validation/exercise_12.py
"""


def validate_refund_request(payload: dict[str, object]) -> tuple[bool, dict[str, object] | str]:
    """Validate a refund tool argument dictionary.

    Rules:
    1. `order_id`: must be a non-empty `str` (strip whitespace).
    2. `amount_usd`: must be `int` or `float` (NOT `bool`), strictly `> 0` and `<= 500.0`.
    3. `reason`: must be one of `{"duplicate_charge", "damaged_item", "cancelled"}`.

    Returns:
    - `(True, {"order_id": clean_id, "amount_usd": float(amount), "reason": reason})` if valid
    - `(False, "<descriptive error message>")` if any rule fails
    """
    # TODO: Implement validate_refund_request
    raise NotImplementedError("Implement validate_refund_request()")


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    ok, res = validate_refund_request(
        {"order_id": " ORD-101 ", "amount_usd": 49, "reason": "duplicate_charge"}
    )
    assert ok is True
    assert res == {"order_id": "ORD-101", "amount_usd": 49.0, "reason": "duplicate_charge"}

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
