# Lesson 15 Exercise: Safety Gates & Nested Decisions
# Complete the TODOs using Modules 01-03 ONLY (ternary, if/elif/else, nested if).

clean_ticket = "please delete my old workspace data"
refund_amount = 0.0
confidence = 0.92
score = 85
has_approval = False
last_error = None

# Default placeholders
priority = "__TODO__"
approval_label = "__TODO__"
is_high_risk = ("delete" in clean_ticket) or ("drop" in clean_ticket) or (refund_amount > 100.0)
gate_decision = "__TODO__"
autonomy_tier = "__TODO__"

# TODO 1: Use a conditional expression (ternary) to set `priority`:
#   "high" if score >= 80 else "normal"


# TODO 2: Use a conditional expression (ternary) to set `approval_label`:
#   "approved" if has_approval else "missing"


# TODO 3: Use a nested `if` to set `gate_decision`:
#   - if is_high_risk:
#       - if has_approval -> "execute"
#       - else -> "escalate"
#   - else -> "execute"


# TODO 4: Use a safety-first `if` / `elif` / `else` ladder to set `autonomy_tier`:
#   - if not clean_ticket -> "ask_clarification"
#   - elif last_error is not None -> "escalate"
#   - elif is_high_risk and (not has_approval) -> "escalate"
#   - elif confidence < 0.70 -> "ask_clarification"
#   - else -> "execute"


# --- Automated checks (do not edit below) ---
passed = 0
failed = 0
todo = 0

if priority == "__TODO__":
    print("[TODO] 1. priority")
    todo = todo + 1
elif priority == "high":
    print("[PASS] 1. priority == 'high'")
    passed = passed + 1
else:
    print(f"[FAIL] 1. priority -> got {priority!r}, expected 'high'")
    failed = failed + 1

if approval_label == "__TODO__":
    print("[TODO] 2. approval_label")
    todo = todo + 1
elif approval_label == "missing":
    print("[PASS] 2. approval_label == 'missing'")
    passed = passed + 1
else:
    print(f"[FAIL] 2. approval_label -> got {approval_label!r}, expected 'missing'")
    failed = failed + 1

if gate_decision == "__TODO__":
    print("[TODO] 3. gate_decision")
    todo = todo + 1
elif gate_decision == "escalate":
    print("[PASS] 3. gate_decision == 'escalate'")
    passed = passed + 1
else:
    print(f"[FAIL] 3. gate_decision -> got {gate_decision!r}, expected 'escalate'")
    failed = failed + 1

if autonomy_tier == "__TODO__":
    print("[TODO] 4. autonomy_tier")
    todo = todo + 1
elif autonomy_tier == "escalate":
    print("[PASS] 4. autonomy_tier == 'escalate'")
    passed = passed + 1
else:
    print(f"[FAIL] 4. autonomy_tier -> got {autonomy_tier!r}, expected 'escalate'")
    failed = failed + 1

print(f"\nSummary: {passed} passed, {failed} failed, {todo} todo")
