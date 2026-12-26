# Lesson 12 Example: Truthiness & None Checks
# Zero forward references: uses only Modules 01-02 + comparisons, bool(), is None / is not None.

# --- Simulated ticket & agent run state ---
empty_ticket = ""
whitespace_ticket = "   "
real_ticket = "Invoice #402 missing PDF"
retry_budget = 0
refund_amount = 0.0
last_error = None
fallback_note = "Timed out after 10s"

print("=== Truthiness Report: bool() ===")
print(f"bool('')          : {bool(empty_ticket)}")
print(f"bool('   ')       : {bool(whitespace_ticket)}   <-- whitespace trap!")
print(f"bool('   '.strip()): {bool(whitespace_ticket.strip())}  <-- fixed!")
print(f"bool(real_ticket) : {bool(real_ticket)}")
print(f"bool(0)           : {bool(retry_budget)}")
print(f"bool(0.0)         : {bool(refund_amount)}")
print(f"bool(None)        : {bool(last_error)}")
print(f"bool(False)       : {bool(False)}")
print()

# --- Safe blank-ticket check using .strip() ---
has_ticket_content = bool(whitespace_ticket.strip())
has_real_content = bool(real_ticket.strip())
print("=== Blank-Ticket Detection ===")
print(f"whitespace_ticket has content: {has_ticket_content}")
print(f"real_ticket has content      : {has_real_content}")
print()

# --- Identity checks for None (is None / is not None) ---
run_succeeded = last_error is None
has_last_error = last_error is not None
has_fallback = fallback_note is not None

print("=== None Identity Checks (is None / is not None) ===")
print(f"last_error is None         : {run_succeeded}")
print(f"last_error is not None     : {has_last_error}")
print(f"fallback_note is not None  : {has_fallback}")
print()

# --- Crucial distinction: 0 is NOT None! ---
print("=== Zero vs None ===")
print(f"retry_budget is None       : {retry_budget is None}")
print(f"bool(retry_budget)         : {bool(retry_budget)}")
print(f"retry_budget == 0          : {retry_budget == 0}")
print(f"retry_budget == False      : {retry_budget == False}  <-- why == is tricky!")
print(f"retry_budget is False      : {retry_budget is False}")
