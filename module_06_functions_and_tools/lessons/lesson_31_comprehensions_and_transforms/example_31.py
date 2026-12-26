# Lesson 31 Example: Comprehensions, Generator Expressions & Memory Pruning
# Uses only concepts from Modules 01-05 plus Lessons 27-31 (no imports).

raw_tags = ["  503 ", "", "Checkout", "   ", "URGENT "]
observations = [
    {"id": "O1", "service": "checkout", "priority": 3, "text": "HTTP 503 outage in region A"},
    {"id": "O2", "service": "theme", "priority": 1, "text": "Minor button alignment note"},
    {"id": "O3", "service": "billing", "priority": 2, "text": "Invoice webhook delayed 40s"},
    {"id": "O4", "service": "checkout", "priority": 2, "text": "Retry queue growing fast"},
]

# 1. List comprehension with transform + if filter
clean_tags = [tag.strip().lower() for tag in raw_tags if tag.strip() != ""]
print("=== Clean Tags (List Comprehension) ===")
print(clean_tags)
print()

# 2. Filtering observations to keep priority >= 2 (pruning low-priority memory)
kept = [obs for obs in observations if obs["priority"] >= 2]
print("=== Kept High-Priority Observations ===")
for obs in kept:
    print(f"{obs['id']} (P{obs['priority']}, {obs['service']}): {obs['text']}")
print()

# 3. Dict comprehension: observation ID -> estimated token count
token_map = {obs["id"]: len(obs["text"]) // 4 for obs in kept}
print("=== Token Map (Dict Comprehension) ===")
print(token_map)
print()

# 4. Set comprehension: unique impacted services
impacted_services = {obs["service"] for obs in kept}
print("=== Impacted Services (Set Comprehension) ===")
print(sorted(impacted_services))
print()

# 5. Generator expressions inside sum(), any(), and all()
total_tokens = sum(len(obs["text"]) // 4 for obs in kept)
has_critical = any(obs["priority"] == 3 for obs in kept)
all_non_empty = all(obs["text"].strip() != "" for obs in kept)
print("=== Token Budget Summary (Generator Expressions) ===")
print(f"total_tokens={total_tokens} | has_critical={has_critical} | all_non_empty={all_non_empty}")
print()

# 6. Readability rule: keep multi-step pruning in a clear loop, not nested comprehensions
budget = 14
selected = []
used_tokens = 0
for obs in sorted(kept, key=lambda item: item["priority"], reverse=True):
    cost = len(obs["text"]) // 4
    if used_tokens + cost <= budget:
        selected.append(obs["id"])
        used_tokens += cost
print(f"Pruned to budget={budget}: selected={selected}, used_tokens={used_tokens}")
