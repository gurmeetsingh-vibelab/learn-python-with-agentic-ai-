# Lesson 13 Solution: if, elif, else & Indentation
# Zero forward references: uses only Modules 01-02 + Lessons 11-13 (no and/or/not yet!).

raw_ticket = "  Missing INVOICE for March subscription  "
confidence = 0.86
clean_ticket = raw_ticket.strip().lower()

# Step 1: Deterministic intent routing (urgent rules first)
if "503" in clean_ticket:
    intent = "outage"
elif "outage" in clean_ticket:
    intent = "outage"
elif "invoice" in clean_ticket:
    intent = "billing"
else:
    intent = "general"

# Step 2: Queue assignment from intent
if intent == "outage":
    queue = "on-call-sre"
elif intent == "billing":
    queue = "billing-team"
else:
    queue = "general-inbox"

# Step 3: Confidence band (highest threshold MUST be checked first!)
if confidence >= 0.90:
    confidence_band = "very-high"
elif confidence >= 0.80:
    confidence_band = "high"
elif confidence >= 0.50:
    confidence_band = "medium"
else:
    confidence_band = "low"

# Step 4: SLA target in minutes
if intent == "outage":
    sla_minutes = 15
elif intent == "billing":
    sla_minutes = 120
else:
    sla_minutes = 240

print("=== Lesson 13 Solution Output ===")
print(f"intent          : {intent}")
print(f"queue           : {queue}")
print(f"confidence_band : {confidence_band}")
print(f"sla_minutes     : {sla_minutes}")
