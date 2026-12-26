# Lesson 13 Exercise: if, elif, else & Indentation
# Complete the TODO sections using ONLY `if`, `elif`, `else` (no `and`/`or`/`not` yet!).

raw_ticket = "  Missing INVOICE for March subscription  "
confidence = 0.86
clean_ticket = raw_ticket.strip().lower()

# Default placeholders — replace each block with if / elif / else logic
intent = "__TODO__"
queue = "__TODO__"
confidence_band = "__TODO__"
sla_minutes = "__TODO__"

# TODO 1: Route `intent` based on `clean_ticket`:
#   - if "503" is in clean_ticket -> "outage"
#   - elif "outage" is in clean_ticket -> "outage"
#   - elif "invoice" is in clean_ticket -> "billing"
#   - else -> "general"


# TODO 2: Assign `queue` from `intent`:
#   - if intent == "outage" -> "on-call-sre"
#   - elif intent == "billing" -> "billing-team"
#   - else -> "general-inbox"


# TODO 3: Assign `confidence_band` from `confidence` (highest threshold FIRST!):
#   - if confidence >= 0.90 -> "very-high"
#   - elif confidence >= 0.80 -> "high"
#   - elif confidence >= 0.50 -> "medium"
#   - else -> "low"


# TODO 4: Assign `sla_minutes` from `intent`:
#   - if intent == "outage" -> 15
#   - elif intent == "billing" -> 120
#   - else -> 240


# --- Automated checks (do not edit below) ---
passed = 0
failed = 0
todo = 0

if intent == "__TODO__":
    print("[TODO] 1. intent")
    todo = todo + 1
elif intent == "billing":
    print("[PASS] 1. intent == 'billing'")
    passed = passed + 1
else:
    print(f"[FAIL] 1. intent -> got {intent!r}, expected 'billing'")
    failed = failed + 1

if queue == "__TODO__":
    print("[TODO] 2. queue")
    todo = todo + 1
elif queue == "billing-team":
    print("[PASS] 2. queue == 'billing-team'")
    passed = passed + 1
else:
    print(f"[FAIL] 2. queue -> got {queue!r}, expected 'billing-team'")
    failed = failed + 1

if confidence_band == "__TODO__":
    print("[TODO] 3. confidence_band")
    todo = todo + 1
elif confidence_band == "high":
    print("[PASS] 3. confidence_band == 'high'")
    passed = passed + 1
else:
    print(f"[FAIL] 3. confidence_band -> got {confidence_band!r}, expected 'high'")
    failed = failed + 1

if sla_minutes == "__TODO__":
    print("[TODO] 4. sla_minutes")
    todo = todo + 1
elif sla_minutes == 120:
    print("[PASS] 4. sla_minutes == 120")
    passed = passed + 1
else:
    print(f"[FAIL] 4. sla_minutes -> got {sla_minutes!r}, expected 120")
    failed = failed + 1

print(f"\nSummary: {passed} passed, {failed} failed, {todo} todo")
