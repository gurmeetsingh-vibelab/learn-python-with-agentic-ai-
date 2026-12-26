# Lesson 12 Solution: Truthiness & None Checks
# Zero forward references: uses only Modules 01-02 + comparisons, bool(), is None / is not None.

blank_ticket = "     "
valid_ticket = "  API returned 503  "
error_count = 0
last_error = None
agent_note = "Escalated to Tier 2"

# Strip whitespace first before testing text truthiness
has_blank_text = bool(blank_ticket.strip())
has_valid_text = bool(valid_ticket.strip())

# Always use `is None` / `is not None` for None checks
is_error_missing = last_error is None
has_agent_note = agent_note is not None

# 0 is falsy, NOT None
is_count_missing = error_count is None
count_is_truthy = bool(error_count)

print("=== Lesson 12 Solution Output ===")
print(f"has_blank_text   : {has_blank_text}")
print(f"has_valid_text   : {has_valid_text}")
print(f"is_error_missing : {is_error_missing}")
print(f"has_agent_note   : {has_agent_note}")
print(f"is_count_missing : {is_count_missing}")
print(f"count_is_truthy  : {count_is_truthy}")
