# Lesson 14 Example: Boolean Logic (and, or, not)
# Zero forward references: uses only Modules 01-02 + Lessons 11-14 (no nested if or ternary yet!).

raw_ticket = "  Checkout API returning 503 for Enterprise customer  "
customer_tier = "enterprise"
has_approval = False
last_error = None
confidence = 0.88
estimated_cost = 45.0
max_auto_cost = 100.0

clean_ticket = raw_ticket.strip().lower()
clean_tier = customer_tier.strip().lower()

print("=== Boolean Logic & Safe Guard Checks ===")

# --- 1. Avoiding the classic `"outage" or "503" in text` trap ---
# Wrong: `"outage" or "503" in clean_ticket` evaluates to "outage" (ALWAYS truthy!).
trap_result = "outage" or "503" in clean_ticket
is_outage = ("outage" in clean_ticket) or ("503" in clean_ticket)
print(f"Trap result ('outage' or '503' in text): {trap_result!r}")
print(f"Correct outage check                     : {is_outage}")

# --- 2. Short-circuit safety guard for None ---
# Because `last_error is not None` is False, Python stops before calling `.lower()`!
is_timeout_error = (last_error is not None) and ("timeout" in last_error.lower())
print(f"Timeout error detected (last_error=None) : {is_timeout_error}")

# --- 3. Operator precedence: not -> and -> or ---
# `and` binds tighter than `or`, so parentheses prevent surprise bugs!
without_parens = True or False and False
with_parens = (True or False) and False
print(f"True or False and False   : {without_parens}")
print(f"(True or False) and False : {with_parens}")

# --- 4. Combining tier, outage status, and approval flags ---
is_paid_tier = (clean_tier == "pro") or (clean_tier == "enterprise")
needs_urgent_page = is_outage and (clean_tier == "enterprise" or is_timeout_error)
can_auto_execute = (
    (not is_outage)
    and (confidence >= 0.80)
    and (estimated_cost <= max_auto_cost)
)
blocked_missing_approval = (estimated_cost > max_auto_cost) and (not has_approval)

print()
print("--- Combined Agent Flags ---")
print(f"is_paid_tier             : {is_paid_tier}")
print(f"needs_urgent_page        : {needs_urgent_page}")
print(f"can_auto_execute         : {can_auto_execute}")
print(f"blocked_missing_approval : {blocked_missing_approval}")

# --- 5. Flat routing decision using combined boolean flags ---
if needs_urgent_page:
    decision = "page_oncall"
elif blocked_missing_approval:
    decision = "wait_for_approval"
elif can_auto_execute:
    decision = "execute"
else:
    decision = "review"

print(f"\nFinal Decision: {decision}")
