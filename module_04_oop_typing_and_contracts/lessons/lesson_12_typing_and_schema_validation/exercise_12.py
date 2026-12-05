"""Lesson 12 Exercise: Validate Structured Refund Tool Arguments.

THE BIG PICTURE:
This exercise is Step 3 of 3 toward the Typed Agent SDK in
`project_typed_agent_sdk`. Just as the SDK's `parse_and_validate_action`
protects tool execution, here you build `validate_refund_request(payload)`.

THE PROBLEM WE ARE SOLVING:
If an LLM outputs `{"amount_usd": true}`, forgetting `isinstance(amount, bool)`
lets `float(True)` silently issue a `$1.00` refund! Strict runtime gates check
types, reject `bool` disguised as numbers, enforce `0.0 < amount <= 500.0`,
validate allowed enums, and normalize whitespace.

HOW THE TESTS WORK:
`run_checks()` tests one valid input (trimming `" ORD-101 "` -> `"ORD-101"` and
normalizing `49` -> `49.0`) plus 5 invalid cases (whitespace `order_id`, `True`
for `amount_usd`, `650` over limit, `0` non-positive, and `"changed_mind"` enum).

HOW TO SOLVE:
1. Replace `raise NotImplementedError(...)` inside `validate_refund_request`
   with your validation logic.
2. Run this file to verify:
       python module_04_oop_typing_and_contracts/lessons/lesson_12_typing_and_schema_validation/exercise_12.py
"""

import sys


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


def _check(label: str, condition: bool) -> None:
    """Print a friendly [PASS]/[FAIL] line and raise AssertionError on failure."""
    status = "[PASS]" if condition else "[FAIL]"
    print(f"{status} {label}")
    if not condition:
        raise AssertionError(label)


def run_checks() -> None:
    """Self-test checks: verify valid normalization and all 5 invalid guards."""
    try:
        ok, res = validate_refund_request(
            {"order_id": " ORD-101 ", "amount_usd": 49, "reason": "duplicate_charge"}
        )
        _check("valid request returns ok=True", ok is True)
        _check(
            "valid request trims order_id and converts amount to float",
            res == {"order_id": "ORD-101", "amount_usd": 49.0, "reason": "duplicate_charge"},
        )

        bad_cases = [
            ("whitespace order_id", {"order_id": "   ", "amount_usd": 10, "reason": "cancelled"}),
            ("bool-as-int trap (True)", {"order_id": "ORD-1", "amount_usd": True, "reason": "cancelled"}),
            ("amount over 500.0 limit", {"order_id": "ORD-1", "amount_usd": 650, "reason": "cancelled"}),
            ("non-positive amount (0)", {"order_id": "ORD-1", "amount_usd": 0, "reason": "cancelled"}),
            ("unsupported reason enum", {"order_id": "ORD-1", "amount_usd": 20, "reason": "changed_mind"}),
        ]
        for label, case in bad_cases:
            ok, err = validate_refund_request(case)
            _check(f"rejects {label}", ok is False and isinstance(err, str) and len(err) > 0)
    except NotImplementedError as err:
        print(f"[TODO] {err} — complete the TODO section above and re-run.")
        sys.exit(1)
    print("All Lesson 12 checks passed!\n")


def live_scenario_demo() -> None:
    """Run a short live refund-validation demo using the learner's validator."""
    print("=== LIVE SCENARIO DEMO ===")
    sample = {"order_id": " ORD-900 ", "amount_usd": 125, "reason": "damaged_item"}
    ok, result = validate_refund_request(sample)
    print(f"Input:  {sample}")
    print(f"Output: ok={ok}, result={result}")


def interactive_playground() -> None:
    """Interactive playground to test custom refund payloads."""
    print("\n--- Interactive Playground (Lesson 12) ---")
    print("Test validate_refund_request() (Enter=default, q=quit).")
    while True:
        try:
            order_id = input("order_id [ORD-202]: ").strip()
            if order_id.lower() == "q":
                break
            order_id = order_id or "ORD-202"

            raw_amt = input("amount_usd [49.5]: ").strip()
            if raw_amt.lower() == "q":
                break
            amount: object = float(raw_amt) if raw_amt else 49.5

            reason = input("reason (duplicate_charge/damaged_item/cancelled) [cancelled]: ").strip()
            if reason.lower() == "q":
                break
            reason = reason or "cancelled"
        except ValueError:
            print("  Please enter a numeric amount (e.g. 49.5).")
            continue
        except (EOFError, KeyboardInterrupt):
            print()
            break

        ok, out = validate_refund_request({"order_id": order_id, "amount_usd": amount, "reason": reason})
        print(f"  -> ok={ok}, result={out}")


if __name__ == "__main__":
    run_checks()
    live_scenario_demo()
    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_playground()
