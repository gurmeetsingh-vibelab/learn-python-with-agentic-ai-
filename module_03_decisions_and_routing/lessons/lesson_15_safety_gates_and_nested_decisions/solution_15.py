# Lesson 15 Solution: Safety Gates & Nested Decisions
# Zero forward references: uses only Modules 01-03.

clean_ticket = "please delete my old workspace data"
refund_amount = 0.0
confidence = 0.92
score = 85
has_approval = False
last_error = None

# 1. Conditional expressions (ternaries) for compact labels
priority = "high" if score >= 80 else "normal"
approval_label = "approved" if has_approval else "missing"

# Risk flag combines destructive keywords and high refund amounts
is_high_risk = ("delete" in clean_ticket) or ("drop" in clean_ticket) or (refund_amount > 100.0)

# 2. Nested `if` approval gate
if is_high_risk:
    if has_approval:
        gate_decision = "execute"
    else:
        gate_decision = "escalate"
else:
    gate_decision = "execute"

# 3. Safety-first flat 3-tier autonomy ladder
if not clean_ticket:
    autonomy_tier = "ask_clarification"
elif last_error is not None:
    autonomy_tier = "escalate"
elif is_high_risk and (not has_approval):
    autonomy_tier = "escalate"
elif confidence < 0.70:
    autonomy_tier = "ask_clarification"
else:
    autonomy_tier = "execute"

print("=== Lesson 15 Solution Output ===")
print(f"priority       : {priority}")
print(f"approval_label : {approval_label}")
print(f"gate_decision  : {gate_decision}")
print(f"autonomy_tier  : {autonomy_tier}")
