# Exercise 10: String Indexing and Slicing
# Complete each TODO using ONLY concepts from Lessons 01–10 (no if/for/def/lists).

record = "LOG-905 | USER: Please reset my API key immediately because the old laptop was lost."

# TODO 1: Get the first character and last character using [0] and [-1]
first_char = ""
last_char = ""

# TODO 2: Slice the log code "LOG-905" using [:7]
log_code = ""

# TODO 3: Use .find("USER: ") to locate the marker, then slice everything after "USER: "
#         (Hint: len("USER: ") is 6, so slice from marker_index + 6 to the end.)
marker_index = -99
user_message = ""

# TODO 4: Use step slicing on tag = "S1E2C3U4" to get every 2nd char ("SECU")
#         and reverse tag using [::-1] ("4U3C2E1S")
tag = "S1E2C3U4"
letters_only = ""
reversed_tag = ""

# TODO 5: Truncate user_message to budget = 32 characters using [:budget] + "..."
budget = 32
truncated_message = ""

print(f"First: {first_char!r} | Last: {last_char!r}")
print(f"Log code: {log_code}")
print(f"Marker index: {marker_index} | User message: {user_message}")
print(f"Letters only: {letters_only} | Reversed: {reversed_tag}")
print(f"Truncated ({len(truncated_message)} chars): {truncated_message}")

# === AUTO-CHECK (Uses 'if' — taught in Module 03!) ===
expected_msg = "Please reset my API key immediately because the old laptop was lost."
expected_trunc = expected_msg[:32] + "..."

print("\n--- AUTO-CHECK RESULTS ---")
if first_char == "" and last_char == "":
    print("[TODO] Task 1: first_char & last_char")
elif first_char == "L" and last_char == ".":
    print("[PASS] Task 1: first_char & last_char")
else:
    print("[FAIL] Task 1: expected 'L' and '.'")

if log_code == "":
    print("[TODO] Task 2: log_code")
elif log_code == "LOG-905":
    print("[PASS] Task 2: log_code")
else:
    print("[FAIL] Task 2: expected -> LOG-905")

if marker_index == -99 and user_message == "":
    print("[TODO] Task 3: marker_index & user_message")
elif marker_index == 10 and user_message == expected_msg:
    print("[PASS] Task 3: marker_index & user_message")
else:
    print("[FAIL] Task 3: expected index 10 and full user message")

if letters_only == "" and reversed_tag == "":
    print("[TODO] Task 4: letters_only & reversed_tag")
elif letters_only == "SECU" and reversed_tag == "4U3C2E1S":
    print("[PASS] Task 4: letters_only & reversed_tag")
else:
    print("[FAIL] Task 4: expected 'SECU' and '4U3C2E1S'")

if truncated_message == "":
    print("[TODO] Task 5: truncated_message")
elif truncated_message == expected_trunc:
    print("[PASS] Task 5: truncated_message")
else:
    print("[FAIL] Task 5: expected ->", expected_trunc)
