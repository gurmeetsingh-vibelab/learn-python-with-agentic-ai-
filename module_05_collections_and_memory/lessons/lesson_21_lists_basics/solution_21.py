# Lesson 21 Solution: Lists Basics
# Reference solution using ONLY Modules 01-04 + Lesson 21 concepts.

# --- Task 1: Build a message buffer ---
messages = []
messages.append("system: ready")
messages.append("user: hi")
messages.append("assistant: hello")

# --- Task 2: Insert a high-priority alert & update an item ---
messages.insert(1, "alert: 503 outage")
messages[-1] = "assistant: checking outage"

# --- Task 3: Extend, remove, and pop ---
observations = ["ping", "noise", "retry"]
observations.extend(["timeout", "recovered"])
observations.remove("noise")
popped_item = observations.pop()

# --- Task 4: Guard an empty list with `if not items:` ---
pending_tasks = []
queue_status = ""
if not pending_tasks:
    queue_status = "IDLE"
else:
    queue_status = "BUSY"

# ================= CHECKS =================
print("=== Lesson 21 Solution Checks ===")

if messages == ["system: ready", "alert: 503 outage", "user: hi", "assistant: checking outage"]:
    print("[PASS] Task 1: Appended the three base messages in order.")
    print("[PASS] Task 2: Inserted alert at index 1 and updated index -1.")
else:
    print(f"[FAIL] Task 1/2: unexpected messages = {messages!r}")

if observations == ["ping", "retry", "timeout"] and popped_item == "recovered":
    print("[PASS] Task 3: Extended, removed 'noise', and popped 'recovered'.")
else:
    print(f"[FAIL] Task 3: got observations={observations!r}, popped_item={popped_item!r}")

if queue_status == "IDLE":
    print("[PASS] Task 4: Detected empty queue safely as 'IDLE'.")
else:
    print(f"[FAIL] Task 4: expected 'IDLE', got {queue_status!r}")
