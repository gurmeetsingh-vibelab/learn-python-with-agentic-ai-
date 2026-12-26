# Lesson 15 Example: Safety Gates & Nested Decisions
# Zero forward references: uses only Modules 01-03 (no def, loops, lists, dicts, imports).

raw_ticket = "  Please refund $250 for duplicate invoice #901  "
customer_tier = "enterprise"
refund_amount = 250.0
confidence = 0.88
score = 88
has_approval = False
last_error = None

clean_ticket = raw_ticket.strip().lower()
clean_tier = customer_tier.strip().lower()

# --- 1. Conditional expressions (ternary) for compact labels ---
priority = "high" if score >= 80 else "normal"
approval_label = "approved" if has_approval else "pending"
is_high_risk = ("delete" in clean_ticket) or ("drop" in clean_ticket) or (refund_amount > 100.0)

print("=== Safety Gate Inputs ===")
print(f"Ticket   : {raw_ticket.strip()!r}")
print(f"Tier     : {clean_tier} | Priority: {priority} | Approval: {approval_label}")
print(f"Refund   : ${refund_amount:.2f} | High risk: {is_high_risk}")
print()

# --- 2. Nested `if` (clear when checking sub-conditions of one specific gate) ---
print("--- Nested `if` Example ---")
if is_high_risk:
    if has_approval:
        nested_action = "execute"
        nested_reason = "High-risk refund approved by human reviewer."
    else:
        nested_action = "escalate"
        nested_reason = "High-risk action blocked until human approves."
else:
    nested_action = "execute"
    nested_reason = "Low-risk action cleared."

print(f"Nested action : {nested_action}")
print(f"Nested reason : {nested_reason}")
print()

# --- 3. Flat `elif` (safety-first 3-tier autonomy ladder!) ---
# Order: blank -> system error -> high-risk w/o approval -> low confidence -> execute
print("--- Flat Safety-First 3-Tier Autonomy Ladder ---")
if not clean_ticket:
    decision = "ask_clarification"
    reason = "Ticket text is blank after stripping spaces."
elif last_error is not None:
    decision = "escalate"
    reason = f"Upstream tool error detected: {last_error}"
elif is_high_risk and (not has_approval):
    decision = "escalate"
    reason = "High-risk action requires human approval first."
elif confidence < 0.70:
    decision = "ask_clarification"
    reason = f"Router confidence too low ({confidence:.2f})."
else:
    decision = "execute"
    reason = "All safety gates passed."

print(f"Decision : {decision}")
print(f"Reason   : {reason}")
