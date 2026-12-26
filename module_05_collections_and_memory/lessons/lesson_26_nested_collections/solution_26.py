# Lesson 26 Solution: Nested Collections
# Reference solution using ONLY Modules 01-05 concepts (no lambda, no comprehensions).

memory = [
    {"role": "system", "content": "Be safe", "priority": 3, "meta": {"source": "policy", "tags": ["pinned"]}},
    {"role": "user", "content": "Hi there", "priority": 1, "meta": {"source": "chat", "tags": ["greeting"]}},
    {"role": "user", "content": "DB 503 outage", "priority": 3, "meta": {"source": "alert", "tags": ["incident", "db"]}},
    {"role": "assistant", "content": "Looking into it", "priority": 2},
]

# --- Task 1: Safe deep .get() chaining ---
sources = []
for msg in memory:
    meta = msg.get("meta") or {}
    sources.append(meta.get("source", "unknown"))

# --- Task 2: Dict of lists (group contents by role) ---
grouped = {}
for msg in memory:
    role = msg["role"]
    if role not in grouped:
        grouped[role] = []
    grouped[role].append(msg["content"])

# --- Task 3: Manual filter ---
high_priority = []
for msg in memory:
    if msg.get("priority", 0) >= 3:
        high_priority.append(msg)

# --- Task 4: Manual sort (NO lambda!) ---
sorted_msgs = memory.copy()
for i in range(len(sorted_msgs)):
    for j in range(i + 1, len(sorted_msgs)):
        if sorted_msgs[j]["priority"] > sorted_msgs[i]["priority"]:
            temp = sorted_msgs[i]
            sorted_msgs[i] = sorted_msgs[j]
            sorted_msgs[j] = temp

# ================= CHECKS =================
print("=== Lesson 26 Solution Checks ===")

if sources == ["policy", "chat", "alert", "unknown"]:
    print("[PASS] Task 1: Safe deep .get() extracted all 4 sources with default 'unknown'.")
else:
    print(f"[FAIL] Task 1: got {sources!r}")

if grouped == {
    "system": ["Be safe"],
    "user": ["Hi there", "DB 503 outage"],
    "assistant": ["Looking into it"],
}:
    print("[PASS] Task 2: Grouped message contents by role.")
else:
    print(f"[FAIL] Task 2: got {grouped!r}")

if len(high_priority) == 2 and high_priority[0]["content"] == "Be safe" and high_priority[1]["content"] == "DB 503 outage":
    print("[PASS] Task 3: Filtered the 2 messages with priority >= 3.")
else:
    print(f"[FAIL] Task 3: got {high_priority!r}")

priorities = []
for item in sorted_msgs:
    priorities.append(item["priority"])
if priorities == [3, 3, 2, 1] and len(sorted_msgs) == 4:
    print("[PASS] Task 4: Manually sorted messages by priority [3, 3, 2, 1] without lambda.")
else:
    print(f"[FAIL] Task 4: expected priorities [3, 3, 2, 1], got {priorities!r}")
