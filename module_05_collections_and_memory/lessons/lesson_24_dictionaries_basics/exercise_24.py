# Lesson 24 Exercise: Dictionaries Basics
# Complete each # TODO section using ONLY Modules 01-04 + Lessons 21-24 concepts.
# Do NOT use sets, nested dicts/lists, def, try/except, import, or comprehensions.
# Run this file until every check at the bottom prints [PASS]!

# --- Task 1: Build a structured LLM message dict ---
# Create a dict named user_msg with keys:
#   "role": "user"
#   "content": "Need invoice #402"
#   "priority": "normal"
user_msg = {}
# TODO: Populate user_msg with the three key/value pairs above.


# --- Task 2: Update, add, and remove keys ---
# Using user_msg:
#   - Update "priority" to "high"
#   - Add "channel": "email"
#   - Remove "channel" with .pop() and store its value in removed_channel
removed_channel = ""
# TODO: Update "priority", add "channel", then pop "channel" into removed_channel.


# --- Task 3: Safe .get() lookup ---
# Look up "account_id" in accounts safely with default "unknown".
accounts = {
    "alice": "enterprise",
    "bob": "starter",
    "carol": "pro",
}
alice_tier = ""
dave_tier = ""
# TODO: Use .get() to look up "alice" into alice_tier and "dave" into dave_tier (default "unknown").


# --- Task 4: Iterate with .items() ---
# Count how many services in service_status have value "up".
service_status = {
    "api": "up",
    "db": "down",
    "cache": "up",
    "worker": "up",
}
up_count = 0
# TODO: Loop with `for name, status in service_status.items():` and count "up" services.


# ================= CHECKS (do not edit below) =================
print("=== Lesson 24 Exercise Checks ===")

if user_msg == {}:
    print("[TODO] Task 1 & 2: user_msg is still empty.")
elif user_msg == {"role": "user", "content": "Need invoice #402", "priority": "high"} and removed_channel == "email":
    print("[PASS] Task 1: Built structured user_msg dictionary.")
    print("[PASS] Task 2: Updated priority, added channel, and popped 'email'.")
else:
    print(f"[FAIL] Task 1/2: user_msg={user_msg!r}, removed_channel={removed_channel!r}")

if alice_tier == "" and dave_tier == "":
    print("[TODO] Task 3: alice_tier and dave_tier are still empty.")
elif alice_tier == "enterprise" and dave_tier == "unknown":
    print("[PASS] Task 3: Safe .get() returned 'enterprise' and default 'unknown'.")
else:
    print(f"[FAIL] Task 3: alice_tier={alice_tier!r}, dave_tier={dave_tier!r}")

if up_count == 0:
    print("[TODO] Task 4: up_count is still 0.")
elif up_count == 3:
    print("[PASS] Task 4: Counted 3 services with status 'up'.")
else:
    print(f"[FAIL] Task 4: expected up_count == 3, got {up_count}")
