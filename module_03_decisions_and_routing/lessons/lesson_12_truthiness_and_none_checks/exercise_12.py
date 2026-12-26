# Lesson 12 Exercise: Truthiness & None Checks
# Replace each `"__TODO__"` placeholder below using ONLY `bool()`, `.strip()`,
# `is None`, `is not None`, and `==` / `!=`.

blank_ticket = "     "
valid_ticket = "  API returned 503  "
error_count = 0
last_error = None
agent_note = "Escalated to Tier 2"

# TODO 1: Check if blank_ticket contains real (non-space) text using bool() + .strip() (False)
has_blank_text = "__TODO__"

# TODO 2: Check if valid_ticket contains real (non-space) text using bool() + .strip() (True)
has_valid_text = "__TODO__"

# TODO 3: Check if last_error is missing using `is None` (True)
is_error_missing = "__TODO__"

# TODO 4: Check if agent_note is present using `is not None` (True)
has_agent_note = "__TODO__"

# TODO 5: Check if error_count is actually None (False — 0 is a number, not None!)
is_count_missing = "__TODO__"

# TODO 6: Check the truthiness of error_count using bool() (False)
count_is_truthy = "__TODO__"


# --- Automated checks (uses `if` from Lesson 13 — do not edit below) ---
passed = 0
failed = 0
todo = 0

if has_blank_text == "__TODO__":
    print("[TODO] 1. has_blank_text")
    todo = todo + 1
elif has_blank_text is False:
    print("[PASS] 1. has_blank_text is False")
    passed = passed + 1
else:
    print(f"[FAIL] 1. has_blank_text -> got {has_blank_text!r}, expected False")
    failed = failed + 1

if has_valid_text == "__TODO__":
    print("[TODO] 2. has_valid_text")
    todo = todo + 1
elif has_valid_text is True:
    print("[PASS] 2. has_valid_text is True")
    passed = passed + 1
else:
    print(f"[FAIL] 2. has_valid_text -> got {has_valid_text!r}, expected True")
    failed = failed + 1

if is_error_missing == "__TODO__":
    print("[TODO] 3. is_error_missing")
    todo = todo + 1
elif is_error_missing is True:
    print("[PASS] 3. is_error_missing is True")
    passed = passed + 1
else:
    print(f"[FAIL] 3. is_error_missing -> got {is_error_missing!r}, expected True")
    failed = failed + 1

if has_agent_note == "__TODO__":
    print("[TODO] 4. has_agent_note")
    todo = todo + 1
elif has_agent_note is True:
    print("[PASS] 4. has_agent_note is True")
    passed = passed + 1
else:
    print(f"[FAIL] 4. has_agent_note -> got {has_agent_note!r}, expected True")
    failed = failed + 1

if is_count_missing == "__TODO__":
    print("[TODO] 5. is_count_missing")
    todo = todo + 1
elif is_count_missing is False:
    print("[PASS] 5. is_count_missing is False")
    passed = passed + 1
else:
    print(f"[FAIL] 5. is_count_missing -> got {is_count_missing!r}, expected False")
    failed = failed + 1

if count_is_truthy == "__TODO__":
    print("[TODO] 6. count_is_truthy")
    todo = todo + 1
elif count_is_truthy is False:
    print("[PASS] 6. count_is_truthy is False")
    passed = passed + 1
else:
    print(f"[FAIL] 6. count_is_truthy -> got {count_is_truthy!r}, expected False")
    failed = failed + 1

print(f"\nSummary: {passed} passed, {failed} failed, {todo} todo")
