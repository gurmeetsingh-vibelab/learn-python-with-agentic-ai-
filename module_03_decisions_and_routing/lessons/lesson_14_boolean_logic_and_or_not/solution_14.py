# Lesson 14 Solution: Boolean Logic (and, or, not)
# Zero forward references: uses only Modules 01-02 + Lessons 11-14 (no nested if or ternary yet!).

clean_ticket = "duplicate invoice refund request"
customer_tier = "enterprise"
has_approval = False
last_error = None
refund_amount = 75.0
confidence = 0.85

# Check each keyword separately with `in` to avoid the `"a" or "b" in text` trap
is_outage = ("outage" in clean_ticket) or ("503" in clean_ticket)

# Short-circuit guard: check `is not None` BEFORE calling `.lower()` or `in`
is_timeout = (last_error is not None) and ("timeout" in last_error.lower())

# Parentheses make `or` happen before `and`
is_priority_refund = (customer_tier == "enterprise" or customer_tier == "pro") and (refund_amount > 50.0)

# Combine positive requirements with `and` and invert flags with `not`
can_auto_refund = (confidence >= 0.80) and (refund_amount <= 100.0) and (not is_outage)
needs_human_approval = (refund_amount > 50.0) and (not has_approval)

print("=== Lesson 14 Solution Output ===")
print(f"is_outage            : {is_outage}")
print(f"is_timeout           : {is_timeout}")
print(f"is_priority_refund   : {is_priority_refund}")
print(f"can_auto_refund      : {can_auto_refund}")
print(f"needs_human_approval : {needs_human_approval}")
