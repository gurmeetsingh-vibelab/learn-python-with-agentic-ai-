# Lesson 23 Example: Tuples & Unpacking
# Agentic AI Tie-In: Tamper-proof (step, tool, outcome) audit log

AGENT_NAME = "AuditLogBot"
print(f"=== {AGENT_NAME}: Immutable Action Audit Log ===")

# 1. A 1-item tuple REQUIRES a trailing comma
single_tag = ("critical",)
not_a_tuple = ("critical")
print(f"type(('critical',)) = {type(single_tag).__name__}")
print(f"type(('critical'))  = {type(not_a_tuple).__name__}")

# 2. A list holds growing entries; each entry is an immutable (step, tool, outcome) tuple
audit_log = [
    (1, "read_ticket", "ok"),
    (2, "check_health", "503_detected"),
    (3, "lookup_runbook", "ok"),
]
audit_log.append((4, "notify_oncall", "sent"))

# 3. Unpacking a single tuple in assignment
first_entry = audit_log[0]
first_step, first_tool, first_outcome = first_entry
print(f"\nFirst record unpacked -> step={first_step}, tool={first_tool}, outcome={first_outcome}")

# 4. Unpacking directly inside a for loop
print("\nAudit trail:")
ok_count = 0
for step, tool, outcome in audit_log:
    print(f"  Step {step} | tool={tool:<15} | outcome={outcome}")
    if outcome == "ok":
        ok_count += 1

# 5. enumerate() yields (index, item) pairs without manual counter math
print("\nIndexed review with enumerate(..., start=1):")
for row_num, entry in enumerate(audit_log, start=1):
    step, tool, outcome = entry
    print(f"  Row #{row_num}: ({step}, {tool}, {outcome})")

print(f"\nTotal entries: {len(audit_log)} | OK outcomes: {ok_count}")
