# Lesson 26 Example: Nested Collections
# Agentic AI Tie-In: Multi-turn conversation memory with role, content, priority, and metadata tags

print("=== Multi-Turn Agent Memory ===")
# 1. List of dictionaries with nested metadata dict & tag list
memory = [
    {
        "role": "system",
        "content": "Respond concisely with verified facts.",
        "priority": 3,
        "meta": {"source": "policy", "tags": ["pinned", "safety"]},
    },
    {
        "role": "user",
        "content": "What is my invoice total?",
        "priority": 1,
        "meta": {"source": "chat", "tags": ["billing"]},
    },
    {
        "role": "user",
        "content": "Checkout returns 503 outage!",
        "priority": 3,
        "meta": {"source": "alert", "tags": ["incident", "503"]},
    },
    {
        "role": "assistant",
        "content": "Checking api-gateway health now.",
        "priority": 2,
    },
]

# 2. Safe deep .get() chaining (handles missing "meta" cleanly!)
print("Memory turns:")
for idx, msg in enumerate(memory, start=1):
    meta = msg.get("meta") or {}
    source = meta.get("source", "internal")
    tags = meta.get("tags", [])
    tag_text = ", ".join(tags) if tags else "none"
    print(f"  {idx}. [{msg['role']}] p={msg['priority']} src={source} tags=[{tag_text}] -> {msg['content']}")

# 3. Dict of lists: grouping message contents by role
by_role = {}
for msg in memory:
    role = msg["role"]
    if role not in by_role:
        by_role[role] = []
    by_role[role].append(msg["content"])

print("\nGrouped by role:")
for role, texts in by_role.items():
    print(f"  {role} ({len(texts)}): {' | '.join(texts)}")

# 4. Manual filtering: keep only high-priority messages (priority >= 2)
important = []
for msg in memory:
    if msg.get("priority", 0) >= 2:
        important.append(msg)

# 5. Manual sorting (NO lambda yet!): sort copy by priority high -> low
ranked = important.copy()
for i in range(len(ranked)):
    for j in range(i + 1, len(ranked)):
        if ranked[j]["priority"] > ranked[i]["priority"]:
            temp = ranked[i]
            ranked[i] = ranked[j]
            ranked[j] = temp

print("\nImportant turns sorted by priority (high -> low):")
for msg in ranked:
    print(f"  p={msg['priority']} [{msg['role']}] {msg['content']}")
