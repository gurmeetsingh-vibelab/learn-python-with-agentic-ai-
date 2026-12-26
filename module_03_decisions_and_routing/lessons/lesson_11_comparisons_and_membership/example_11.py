# Lesson 11 Example: Comparisons & Membership Checks
# Zero forward references: uses only Modules 01-02 + comparisons & `in` / `not in`.

# --- Simulated incoming support ticket & metadata ---
raw_ticket = "  URGENT: HTTP 503 Outage on checkout API!  "
customer_tier = "Enterprise"
confidence = 0.84
min_confidence = 0.80
token_count = 412
max_tokens = 500
retry_count = 2

# --- Step 1: Normalize text before checking words ---
clean_ticket = raw_ticket.strip().lower()
clean_tier = customer_tier.strip().lower()

print("=== Ticket Signal Report ===")
print(f"Raw ticket   : {raw_ticket!r}")
print(f"Clean ticket : {clean_ticket!r}")
print(f"Clean tier   : {clean_tier!r}")
print()

# --- Step 2: Case-sensitivity trap vs normalized membership ---
raw_has_outage = "outage" in raw_ticket
clean_has_outage = "outage" in clean_ticket
has_503 = "503" in clean_ticket
has_invoice = "invoice" in clean_ticket
no_refund_mention = "refund" not in clean_ticket

print("--- Membership Checks (in / not in) ---")
print(f"'outage' in raw_ticket   : {raw_has_outage}")
print(f"'outage' in clean_ticket : {clean_has_outage}")
print(f"'503' in clean_ticket    : {has_503}")
print(f"'invoice' in clean_ticket: {has_invoice}")
print(f"'refund' not in ticket   : {no_refund_mention}")
print()

# --- Step 3: Equality and inequality (== and !=) ---
is_enterprise = clean_tier == "enterprise"
is_not_free = clean_tier != "free"

print("--- Equality Checks (== / !=) ---")
print(f"clean_tier == 'enterprise': {is_enterprise}")
print(f"clean_tier != 'free'      : {is_not_free}")
print()

# --- Step 4: Numeric threshold comparisons (<, <=, >, >=) ---
is_confident = confidence >= min_confidence
within_budget = token_count <= max_tokens
over_budget = token_count > max_tokens
retries_left = retry_count < 3

print("--- Numeric Threshold Checks (<, <=, >, >=) ---")
print(f"confidence >= 0.80 ({confidence} >= {min_confidence}) : {is_confident}")
print(f"token_count <= 500 ({token_count} <= {max_tokens}): {within_budget}")
print(f"token_count > 500  ({token_count} > {max_tokens}) : {over_budget}")
print(f"retry_count < 3    ({retry_count} < 3)        : {retries_left}")
