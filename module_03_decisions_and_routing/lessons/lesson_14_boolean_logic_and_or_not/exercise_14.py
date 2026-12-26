# Lesson 14 Exercise: Boolean Logic (and, or, not)
# Replace each `"__TODO__"` placeholder using ONLY `and`, `or`, `not`, parentheses,
# comparisons, `in`, `is not None`, and string methods.

clean_ticket = "duplicate invoice refund request"
customer_tier = "enterprise"
has_approval = False
last_error = None
refund_amount = 75.0
confidence = 0.85

# TODO 1: Check whether "outage" is in clean_ticket OR "503" is in clean_ticket (False)
# Warning: avoid the `"outage" or "503" in clean_ticket` trap!
is_outage = "__TODO__"

# TODO 2: Safely check whether last_error is not None AND "timeout" is in last_error.lower() (False)
# Hint: put `last_error is not None` on the LEFT so short-circuiting protects you!
is_timeout = "__TODO__"

# TODO 3: True if (customer_tier == "enterprise" OR customer_tier == "pro") AND refund_amount > 50 (True)
# Hint: use parentheses around the `or` part!
is_priority_refund = "__TODO__"

# TODO 4: True if confidence >= 0.80 AND refund_amount <= 100.0 AND NOT is_outage (True)
can_auto_refund = "__TODO__"

# TODO 5: True if refund_amount > 50.0 AND NOT has_approval (True)
needs_human_approval = "__TODO__"


# --- Automated checks (do not edit below) ---
passed = 0
failed = 0
todo = 0

if is_outage == "__TODO__":
    print("[TODO] 1. is_outage")
    todo = todo + 1
elif is_outage is False:
    print("[PASS] 1. is_outage is False")
    passed = passed + 1
else:
    print(f"[FAIL] 1. is_outage -> got {is_outage!r}, expected False")
    failed = failed + 1

if is_timeout == "__TODO__":
    print("[TODO] 2. is_timeout")
    todo = todo + 1
elif is_timeout is False:
    print("[PASS] 2. is_timeout is False")
    passed = passed + 1
else:
    print(f"[FAIL] 2. is_timeout -> got {is_timeout!r}, expected False")
    failed = failed + 1

if is_priority_refund == "__TODO__":
    print("[TODO] 3. is_priority_refund")
    todo = todo + 1
elif is_priority_refund is True:
    print("[PASS] 3. is_priority_refund is True")
    passed = passed + 1
else:
    print(f"[FAIL] 3. is_priority_refund -> got {is_priority_refund!r}, expected True")
    failed = failed + 1

if can_auto_refund == "__TODO__":
    print("[TODO] 4. can_auto_refund")
    todo = todo + 1
elif can_auto_refund is True:
    print("[PASS] 4. can_auto_refund is True")
    passed = passed + 1
else:
    print(f"[FAIL] 4. can_auto_refund -> got {can_auto_refund!r}, expected True")
    failed = failed + 1

if needs_human_approval == "__TODO__":
    print("[TODO] 5. needs_human_approval")
    todo = todo + 1
elif needs_human_approval is True:
    print("[PASS] 5. needs_human_approval is True")
    passed = passed + 1
else:
    print(f"[FAIL] 5. needs_human_approval -> got {needs_human_approval!r}, expected True")
    failed = failed + 1

print(f"\nSummary: {passed} passed, {failed} failed, {todo} todo")
