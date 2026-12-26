# Lesson 26 Exercise: Nested Collections
# Complete each # TODO section using ONLY Modules 01-05 concepts.
# Do NOT use def, lambda, class, try/except, import, type hints, or comprehensions!
# Run this file until every check at the bottom prints [PASS]!

memory = [
    {"role": "system", "content": "Be safe", "priority": 3, "meta": {"source": "policy", "tags": ["pinned"]}},
    {"role": "user", "content": "Hi there", "priority": 1, "meta": {"source": "chat", "tags": ["greeting"]}},
    {"role": "user", "content": "DB 503 outage", "priority": 3, "meta": {"source": "alert", "tags": ["incident", "db"]}},
    {"role": "assistant", "content": "Looking into it", "priority": 2},
]

# --- Task 1: Safe deep .get() chaining ---
# Build a list named sources containing the "source" string for every message in memory,
# defaulting to "unknown" if "meta" or "source" is missing.
sources = []
# TODO: Loop through memory using `meta = msg.get("meta") or {}` and append `meta.get("source", "unknown")`.


# --- Task 2: Dict of lists (group contents by role) ---
# Build grouped so grouped["user"] == ["Hi there", "DB 503 outage"], etc.
grouped = {}
# TODO: Group each msg["content"] into grouped[msg["role"]].


# --- Task 3: Manual filter ---
# Build high_priority containing only messages with priority >= 3 (in original order).
high_priority = []
# TODO: Loop through memory and append messages where msg.get("priority", 0) >= 3.


# --- Task 4: Manual sort (NO lambda!) ---
# Sort a copy of memory by priority descending (3, 3, 2, 1) using nested for loops.
# Store the sorted list of content strings (or dicts) — specifically, store the sorted dicts in sorted_msgs.
sorted_msgs = []
# TODO: Copy memory into sorted_msgs and swap whenever sorted_msgs[j]["priority"] > sorted_msgs[i]["priority"].


# ================= CHECKS (do not edit below) =================
print("=== Lesson 26 Exercise Checks ===")

if sources == []:
    print("[TODO] Task 1: sources is still empty.")
elif sources == ["policy", "chat", "alert", "unknown"]:
    print("[PASS] Task 1: Safe deep .get() extracted all 4 sources with default 'unknown'.")
else:
    print(f"[FAIL] Task 1: got {sources!r}")

if grouped == {}:
    print("[TODO] Task 2: grouped is still empty.")
elif grouped == {
    "system": ["Be safe"],
    "user": ["Hi there", "DB 503 outage"],
    "assistant": ["Looking into it"],
}:
    print("[PASS] Task 2: Grouped message contents by role.")
else:
    print(f"[FAIL] Task 2: got {grouped!r}")

if high_priority == []:
    print("[TODO] Task 3: high_priority is still empty.")
elif len(high_priority) == 2 and high_priority[0]["content"] == "Be safe" and high_priority[1]["content"] == "DB 503 outage":
    print("[PASS] Task 3: Filtered the 2 messages with priority >= 3.")
else:
    print(f"[FAIL] Task 3: got {high_priority!r}")

if sorted_msgs == []:
    print("[TODO] Task 4: sorted_msgs is still empty.")
else:
    priorities = []
    for item in sorted_msgs:
        priorities.append(item["priority"])
    if priorities == [3, 3, 2, 1] and len(sorted_msgs) == 4:
        print("[PASS] Task 4: Manually sorted messages by priority [3, 3, 2, 1] without lambda.")
    else:
        print(f"[FAIL] Task 4: expected priorities [3, 3, 2, 1], got {priorities!r}")
