# Lesson 11 Solution: Comparisons & Membership Checks
# Zero forward references: uses only Modules 01-02 + comparisons & `in` / `not in`.

raw_ticket = "  Billing Alert: INVOICE #8841 failed with 503 error  "
customer_tier = "PRO"
confidence = 0.72
token_count = 620
max_tokens = 500
retry_count = 3

# Step 1: Normalize both text fields to lowercase without outer spaces
clean_ticket = raw_ticket.strip().lower()
clean_tier = customer_tier.strip().lower()

# Step 2: Check keyword presence safely on lowercase text
has_503 = "503" in clean_ticket
has_invoice = "invoice" in clean_ticket
no_outage = "outage" not in clean_ticket

# Step 3: Compare tier labels with == and !=
is_pro = clean_tier == "pro"
is_paid_tier = clean_tier != "free"

# Step 4: Compare numeric thresholds
meets_confidence = confidence >= 0.80
is_over_budget = token_count > max_tokens
within_retry_limit = retry_count <= 3

print("=== Lesson 11 Solution Output ===")
print(f"has_503            : {has_503}")
print(f"has_invoice        : {has_invoice}")
print(f"no_outage          : {no_outage}")
print(f"is_pro             : {is_pro}")
print(f"is_paid_tier       : {is_paid_tier}")
print(f"meets_confidence   : {meets_confidence}")
print(f"is_over_budget     : {is_over_budget}")
print(f"within_retry_limit : {within_retry_limit}")
