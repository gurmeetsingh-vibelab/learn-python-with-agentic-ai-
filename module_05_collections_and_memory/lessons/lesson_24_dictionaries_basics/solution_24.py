# Lesson 24 Solution: Dictionaries Basics
# Reference solution using ONLY Modules 01-04 + Lessons 21-24 concepts.

# --- Task 1: Build a structured LLM message dict ---
user_msg = {
    "role": "user",
    "content": "Need invoice #402",
    "priority": "normal",
}

# --- Task 2: Update, add, and remove keys ---
user_msg["priority"] = "high"
user_msg["channel"] = "email"
removed_channel = user_msg.pop("channel")

# --- Task 3: Safe .get() lookup ---
accounts = {
    "alice": "enterprise",
    "bob": "starter",
    "carol": "pro",
}
alice_tier = accounts.get("alice", "unknown")
dave_tier = accounts.get("dave", "unknown")

# --- Task 4: Iterate with .items() ---
service_status = {
    "api": "up",
    "db": "down",
    "cache": "up",
    "worker": "up",
}
up_count = 0
for name, status in service_status.items():
    if status == "up":
        up_count += 1

# ================= CHECKS =================
print("=== Lesson 24 Solution Checks ===")

if user_msg == {"role": "user", "content": "Need invoice #402", "priority": "high"} and removed_channel == "email":
    print("[PASS] Task 1: Built structured user_msg dictionary.")
    print("[PASS] Task 2: Updated priority, added channel, and popped 'email'.")
else:
    print(f"[FAIL] Task 1/2: user_msg={user_msg!r}, removed_channel={removed_channel!r}")

if alice_tier == "enterprise" and dave_tier == "unknown":
    print("[PASS] Task 3: Safe .get() returned 'enterprise' and default 'unknown'.")
else:
    print(f"[FAIL] Task 3: alice_tier={alice_tier!r}, dave_tier={dave_tier!r}")

if up_count == 3:
    print("[PASS] Task 4: Counted 3 services with status 'up'.")
else:
    print(f"[FAIL] Task 4: expected up_count == 3, got {up_count}")
