# Project: Smart Support Ticket Router & Safety Gate (Module 03)
# Strictly uses Modules 01-03 concepts only (no def, loops, lists, dicts, imports, or try).

print("=== Smart Support Ticket Router & Safety Gate ===")
raw_ticket = input("Ticket message: ")
raw_tier = input("Customer tier (enterprise/pro/free): ")
action_cost = float(input("Estimated action/refund cost (USD): "))
confidence = float(input("Router confidence (0.0 to 1.0): "))
raw_error = input("Last error (leave blank if none): ")
raw_approval = input("Human approval granted? (yes/no): ")

# 1. Clean and normalize inputs
clean_ticket = raw_ticket.strip().lower()
clean_tier = raw_tier.strip().lower()
last_error = raw_error.strip() if raw_error.strip() else None
has_approval = raw_approval.strip().lower() == "yes"

# 2. Deterministic intent detection (urgent intents checked first)
if ("503" in clean_ticket) or ("outage" in clean_ticket) or ("down" in clean_ticket):
    intent = "outage"
    queue = "on-call-sre"
elif ("delete" in clean_ticket) or ("drop" in clean_ticket) or ("breach" in clean_ticket):
    intent = "security"
    queue = "security-ops"
elif ("invoice" in clean_ticket) or ("refund" in clean_ticket) or ("billing" in clean_ticket):
    intent = "billing"
    queue = "billing-team"
else:
    intent = "general"
    queue = "general-inbox"

# 3. Risk, priority, and approval labels
is_high_risk = (intent == "security") or ("cancel account" in clean_ticket) or (action_cost > 100.0)
is_urgent = (intent == "outage") and (clean_tier == "enterprise" or clean_tier == "pro")
priority = "high" if (is_urgent or is_high_risk or intent == "outage") else "normal"
risk_label = "high" if is_high_risk else "low"
approval_label = "approved" if has_approval else "pending"
error_label = "none" if last_error is None else last_error

# 4. Safety-first 3-tier autonomy ladder (execute is ALWAYS last!)
if not clean_ticket:
    decision = "ask_clarification"
    reason = "Ticket message is blank after stripping spaces."
elif last_error is not None:
    decision = "escalate"
    reason = f"Upstream tool error present: {last_error}"
elif is_high_risk and (not has_approval):
    decision = "escalate"
    reason = "High-risk action blocked until human approval is granted."
elif is_urgent:
    decision = "escalate"
    reason = f"Active outage for {clean_tier} customer — page {queue}."
elif confidence < 0.70:
    decision = "ask_clarification"
    reason = f"Router confidence ({confidence:.2f}) is below 0.70."
else:
    decision = "execute"
    reason = "All safety gates passed."

print(f"\n--- Routing Report ---\nINTENT   : {intent} ({queue})\nPRIORITY : {priority} | RISK: {risk_label}\nCOST     : ${action_cost:.2f} | CONFIDENCE: {confidence:.2f}\nAPPROVAL : {approval_label} | ERROR: {error_label}\nDECISION : {decision}\nREASON   : {reason}")
