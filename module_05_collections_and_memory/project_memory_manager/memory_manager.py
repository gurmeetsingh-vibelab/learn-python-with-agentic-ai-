# Project: Conversation Memory & Sliding-Window Manager
# Uses ONLY Modules 01-05 concepts (strict zero-forward-reference script).

AGENT_NAME = "MemoryWindowAgent"
WINDOW_SIZE = 3
print(f"=== {AGENT_NAME}: Conversation Memory & Sliding Window ===")

# 1. RBAC permission sets (operator role = 'support')
role_permissions = {
    "viewer": {"read_ticket", "search_kb"},
    "support": {"read_ticket", "search_kb", "create_note", "check_status"},
    "admin": {"read_ticket", "search_kb", "create_note", "check_status", "rollback_deploy"},
}
active_role = "support"
allowed_tools = role_permissions.get(active_role, set())
requested_tools = {"read_ticket", "check_status", "rollback_deploy", "delete_database"}

approved_tools = requested_tools & allowed_tools
blocked_tools = requested_tools - allowed_tools

print(f"\nActive role     : {active_role}")
print(f"Approved tools  : {sorted(approved_tools)}")
print(f"Blocked tools   : {sorted(blocked_tools)}")

# 2. Nested conversation memory (list of dicts with optional meta dict & tags list)
history = [
    {"role": "system", "content": "Answer safely with verified facts.", "priority": 3, "meta": {"tags": ["pinned"]}},
    {"role": "user", "content": "Hello!", "priority": 1, "meta": {"tags": ["greeting"]}},
    {"role": "assistant", "content": "Hi! How can I help today?", "priority": 1},
    {"role": "user", "content": "Checkout throws 503 outage", "priority": 3, "meta": {"tags": ["incident", "503"]}},
    {"role": "assistant", "content": "Running health check now.", "priority": 2},
]

# Append a new live turn safely onto history
history.append({"role": "user", "content": "EU users still seeing 503", "priority": 3, "meta": {"tags": ["eu", "503"]}})

# 3. Immutable tuple audit log: (step, tool, outcome)
audit_log = []
visited_sources = set()
raw_sources = ["kb/503-runbook", "status/eu-api", "kb/503-runbook", "status/db-primary"]

step_num = 0
for tool in sorted(requested_tools):
    step_num += 1
    if tool in allowed_tools:
        audit_log.append((step_num, tool, "approved"))
    else:
        audit_log.append((step_num, tool, "denied"))

for src in raw_sources:
    if src not in visited_sources:
        visited_sources.add(src)
        step_num += 1
        audit_log.append((step_num, "fetch_source", f"loaded:{src}"))

# 4. Safe sliding window (pinned system prompt + last WINDOW_SIZE turns; avoids -0: trap)
working_history = history.copy()
if WINDOW_SIZE > 0:
    recent_turns = working_history[1:][-WINDOW_SIZE:]
else:
    recent_turns = []
context_window = [working_history[0]] + recent_turns

# 5. Count messages by role and priority across full history
role_counts = {}
priority_counts = {}
for msg in history:
    role = msg["role"]
    prio = msg.get("priority", 1)
    role_counts[role] = role_counts.get(role, 0) + 1
    priority_counts[prio] = priority_counts.get(prio, 0) + 1

# 6. Build readable window & reports
print(f"\n=== Pinned Context Window ({len(context_window)}/{len(history)} turns) ===")
window_lines = []
for idx, msg in enumerate(context_window, start=1):
    meta = msg.get("meta") or {}
    tags = meta.get("tags", [])
    tag_label = ",".join(tags) if tags else "none"
    line = f"[{idx}] {msg['role']} (p={msg.get('priority', 1)}, tags={tag_label}): {msg['content']}"
    window_lines.append(line)
print(" | ".join(window_lines))

print("\n=== Immutable Audit Log ===")
for step, tool, outcome in audit_log:
    print(f"  Step {step:02d} | {tool:<16} | {outcome}")

print("\n=== Memory Telemetry ===")
print(f"Unique sources loaded : {len(visited_sources)} -> {sorted(visited_sources)}")
print(f"Role counts           : {role_counts}")
print(f"Priority counts       : {priority_counts}")
