# Lesson 11 Exercise: Comparisons & Membership Checks
# Replace each `None` placeholder below using ONLY comparisons (==, !=, <, <=, >, >=),
# membership (`in`, `not in`), and `.strip()` / `.lower()` from Module 02.

raw_ticket = "  Billing Alert: INVOICE #8841 failed with 503 error  "
customer_tier = "PRO"
confidence = 0.72
token_count = 620
max_tokens = 500
retry_count = 3

# Step 1: Normalize the text fields (already done for you!)
clean_ticket = raw_ticket.strip().lower()
clean_tier = customer_tier.strip().lower()

# TODO 1: Check whether "503" is inside clean_ticket (True)
has_503 = None

# TODO 2: Check whether "invoice" is inside clean_ticket (True)
has_invoice = None

# TODO 3: Check whether "outage" is NOT inside clean_ticket (True)
no_outage = None

# TODO 4: Check whether clean_tier is equal to "pro" (True)
is_pro = None

# TODO 5: Check whether clean_tier is NOT equal to "free" (True)
is_paid_tier = None

# TODO 6: Check whether confidence is at least 0.80 (False)
meets_confidence = None

# TODO 7: Check whether token_count is greater than max_tokens (True)
is_over_budget = None

# TODO 8: Check whether retry_count is at most 3 (True)
within_retry_limit = None


# --- Automated checks (uses `if` from Lesson 13 — do not edit below) ---
passed = 0
failed = 0
todo = 0

if has_503 is None:
    print("[TODO] 1. has_503")
    todo = todo + 1
elif has_503 is True:
    print("[PASS] 1. has_503 == True")
    passed = passed + 1
else:
    print(f"[FAIL] 1. has_503 -> got {has_503!r}, expected True")
    failed = failed + 1

if has_invoice is None:
    print("[TODO] 2. has_invoice")
    todo = todo + 1
elif has_invoice is True:
    print("[PASS] 2. has_invoice == True")
    passed = passed + 1
else:
    print(f"[FAIL] 2. has_invoice -> got {has_invoice!r}, expected True")
    failed = failed + 1

if no_outage is None:
    print("[TODO] 3. no_outage")
    todo = todo + 1
elif no_outage is True:
    print("[PASS] 3. no_outage == True")
    passed = passed + 1
else:
    print(f"[FAIL] 3. no_outage -> got {no_outage!r}, expected True")
    failed = failed + 1

if is_pro is None:
    print("[TODO] 4. is_pro")
    todo = todo + 1
elif is_pro is True:
    print("[PASS] 4. is_pro == True")
    passed = passed + 1
else:
    print(f"[FAIL] 4. is_pro -> got {is_pro!r}, expected True")
    failed = failed + 1

if is_paid_tier is None:
    print("[TODO] 5. is_paid_tier")
    todo = todo + 1
elif is_paid_tier is True:
    print("[PASS] 5. is_paid_tier == True")
    passed = passed + 1
else:
    print(f"[FAIL] 5. is_paid_tier -> got {is_paid_tier!r}, expected True")
    failed = failed + 1

if meets_confidence is None:
    print("[TODO] 6. meets_confidence")
    todo = todo + 1
elif meets_confidence is False:
    print("[PASS] 6. meets_confidence == False")
    passed = passed + 1
else:
    print(f"[FAIL] 6. meets_confidence -> got {meets_confidence!r}, expected False")
    failed = failed + 1

if is_over_budget is None:
    print("[TODO] 7. is_over_budget")
    todo = todo + 1
elif is_over_budget is True:
    print("[PASS] 7. is_over_budget == True")
    passed = passed + 1
else:
    print(f"[FAIL] 7. is_over_budget -> got {is_over_budget!r}, expected True")
    failed = failed + 1

if within_retry_limit is None:
    print("[TODO] 8. within_retry_limit")
    todo = todo + 1
elif within_retry_limit is True:
    print("[PASS] 8. within_retry_limit == True")
    passed = passed + 1
else:
    print(f"[FAIL] 8. within_retry_limit -> got {within_retry_limit!r}, expected True")
    failed = failed + 1

print(f"\nSummary: {passed} passed, {failed} failed, {todo} todo")
