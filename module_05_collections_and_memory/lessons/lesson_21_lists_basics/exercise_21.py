# Lesson 21 Exercise: Lists Basics
# Complete each # TODO section using ONLY Modules 01-04 + Lesson 21 concepts (lists).
# Do NOT use slicing, tuples, dicts, sets, def, try/except, import, or comprehensions.
# Run this file until every check at the bottom prints [PASS]!

# --- Task 1: Build a message buffer ---
# Start with an empty list called messages.
# Append "system: ready", then "user: hi", then "assistant: hello".
messages = []
# TODO: Append the three strings above to messages in order.


# --- Task 2: Insert a high-priority alert & update an item ---
# Using messages (after Task 1):
#   - Insert "alert: 503 outage" at index 1
#   - Update the last item (index -1) to "assistant: checking outage"
# TODO: Insert at index 1 and update index -1 of messages.


# --- Task 3: Extend, remove, and pop ---
# Start with observations = ["ping", "noise", "retry"]
#   - Extend observations with ["timeout", "recovered"]
#   - Remove "noise" using .remove()
#   - Pop the last item and store it in popped_item
observations = ["ping", "noise", "retry"]
popped_item = ""
# TODO: Extend, remove "noise", and pop the last item into popped_item.


# --- Task 4: Guard an empty list with `if not items:` ---
# Check if pending_tasks is empty. If it is empty, set queue_status to "IDLE",
# otherwise set queue_status to "BUSY".
pending_tasks = []
queue_status = ""
# TODO: Use `if not pending_tasks:` to set queue_status.


# ================= CHECKS (do not edit below) =================
print("=== Lesson 21 Exercise Checks ===")

if len(messages) == 0:
    print("[TODO] Task 1 & 2: messages is still empty.")
elif messages == ["system: ready", "alert: 503 outage", "user: hi", "assistant: checking outage"]:
    print("[PASS] Task 1: Appended the three base messages in order.")
    print("[PASS] Task 2: Inserted alert at index 1 and updated index -1.")
elif messages == ["system: ready", "user: hi", "assistant: hello"]:
    print("[PASS] Task 1: Appended the three base messages in order.")
    print("[TODO] Task 2: Insert 'alert: 503 outage' at index 1 and update index -1.")
else:
    print(f"[FAIL] Task 1/2: unexpected messages = {messages!r}")

if observations == ["ping", "noise", "retry"] and popped_item == "":
    print("[TODO] Task 3: observations has not been updated yet.")
elif observations == ["ping", "retry", "timeout"] and popped_item == "recovered":
    print("[PASS] Task 3: Extended, removed 'noise', and popped 'recovered'.")
else:
    print(f"[FAIL] Task 3: got observations={observations!r}, popped_item={popped_item!r}")

if queue_status == "":
    print("[TODO] Task 4: queue_status is still empty.")
elif queue_status == "IDLE":
    print("[PASS] Task 4: Detected empty queue safely as 'IDLE'.")
else:
    print(f"[FAIL] Task 4: expected 'IDLE', got {queue_status!r}")
