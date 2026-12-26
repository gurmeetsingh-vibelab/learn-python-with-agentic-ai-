# Exercise 08: String Methods and Immutability
# Complete each TODO using ONLY concepts from Lessons 01–08 (no f-strings, no slicing).

raw_email = "   Dev.KUMAR@Acme.ORG  \t\n"
raw_agent = "  billing triage bot  "
raw_body = "  ERROR: invoice missing. Please fix this error ASAP!  "

# TODO 1: Chain .strip() and .lower() to clean raw_email
clean_email = ""

# TODO 2: Chain .strip() and .title() to format raw_agent
clean_agent = ""

# TODO 3: Chain .strip(), .lower(), and .replace("asap!", "soon.") to clean raw_body
clean_body = ""

# TODO 4: Use .startswith() and .endswith() on clean_body:
#         Check if clean_body starts with "error:" and ends with "soon."
starts_with_error = None
ends_with_soon = None

# TODO 5: Use .count() on clean_body to count how many times "error" appears
error_count = 0

print("Email:", clean_email)
print("Agent:", clean_agent)
print("Body:", clean_body)
print("Starts with 'error:':", starts_with_error)
print("Ends with 'soon.':", ends_with_soon)
print("Count of 'error':", error_count)
print("Original raw_email still messy? Length:", len(raw_email))

# === AUTO-CHECK (Uses 'if' — taught in Module 03!) ===
print("\n--- AUTO-CHECK RESULTS ---")
if clean_email == "":
    print("[TODO] Task 1: clean_email")
elif clean_email == "dev.kumar@acme.org":
    print("[PASS] Task 1: clean_email")
else:
    print("[FAIL] Task 1: expected -> dev.kumar@acme.org")

if clean_agent == "":
    print("[TODO] Task 2: clean_agent")
elif clean_agent == "Billing Triage Bot":
    print("[PASS] Task 2: clean_agent")
else:
    print("[FAIL] Task 2: expected -> Billing Triage Bot")

expected_body = "error: invoice missing. please fix this error soon."
if clean_body == "":
    print("[TODO] Task 3: clean_body")
elif clean_body == expected_body:
    print("[PASS] Task 3: clean_body")
else:
    print("[FAIL] Task 3: expected ->", expected_body)

if starts_with_error is None or ends_with_soon is None:
    print("[TODO] Task 4: starts_with_error & ends_with_soon")
elif starts_with_error is True and ends_with_soon is True:
    print("[PASS] Task 4: starts_with_error & ends_with_soon")
else:
    print("[FAIL] Task 4: both should be True")

if error_count == 0:
    print("[TODO] Task 5: error_count")
elif error_count == 2:
    print("[PASS] Task 5: error_count")
else:
    print("[FAIL] Task 5: expected -> 2")
