# Lesson 13 Example: if, elif, else & Indentation
# Zero forward references: uses only Modules 01-02 + Lessons 11-13 (no and/or/not yet!).

raw_ticket = "  API returned 503 during checkout  "
confidence = 0.91

clean_ticket = raw_ticket.strip().lower()

print("=== Deterministic Intent Router ===")
print(f"Ticket: {raw_ticket.strip()!r}")

# --- 1. Simple `if` statement (runs only when True) ---
if len(clean_ticket) == 0:
    print("Warning: ticket is empty!")

# --- 2. `if` / `else` (exactly two paths) ---
if confidence >= 0.80:
    confidence_status = "high"
else:
    confidence_status = "low"

print(f"Confidence ({confidence:.2f}): {confidence_status}")

# --- 3. `if` / `elif` / `else` chain (first matching branch wins!) ---
# Order matters: most urgent intents go at the top.
if "503" in clean_ticket:
    intent = "outage"
    queue = "on-call-sre"
elif "outage" in clean_ticket:
    intent = "outage"
    queue = "on-call-sre"
elif "invoice" in clean_ticket:
    intent = "billing"
    queue = "billing-team"
elif "refund" in clean_ticket:
    intent = "billing"
    queue = "billing-team"
elif "password" in clean_ticket:
    intent = "account"
    queue = "account-support"
else:
    intent = "general"
    queue = "general-inbox"

print(f"Routed intent : {intent}")
print(f"Target queue  : {queue}")

# --- 4. Branch ordering demo: specific threshold MUST come before broad one ---
if confidence >= 0.90:
    band = "auto-trusted"
elif confidence >= 0.70:
    band = "review-needed"
else:
    band = "low-confidence"

print(f"Confidence band: {band}")

# --- 5. SLA lookup based on routed intent ---
if intent == "outage":
    sla_minutes = 15
elif intent == "billing":
    sla_minutes = 120
else:
    sla_minutes = 240

print(f"SLA target    : {sla_minutes} minutes")
