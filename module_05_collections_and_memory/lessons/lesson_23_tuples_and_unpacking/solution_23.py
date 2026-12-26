# Lesson 23 Solution: Tuples & Unpacking
# Reference solution using ONLY Modules 01-04 + Lessons 21-23 concepts.

# --- Task 1: Create a 1-item tuple ---
pinned_flag = ("pinned",)

# --- Task 2: Unpack a tuple in assignment ---
event = (3, "retry_api", "timeout")
step_num, tool_name, result = event

# --- Task 3: Loop & unpack audit records ---
audit_log = [
    (1, "read_ticket", "ok"),
    (2, "check_db", "ok"),
    (3, "rollback", "blocked"),
    (4, "notify_oncall", "ok"),
]
ok_tools = []
for step, tool, outcome in audit_log:
    if outcome == "ok":
        ok_tools.append(tool)

# --- Task 4: Use enumerate() with start=1 ---
tools = ["read_ticket", "check_db", "notify_oncall"]
numbered_lines = []
for idx, name in enumerate(tools, start=1):
    numbered_lines.append(f"{idx}. {name}")

# ================= CHECKS =================
print("=== Lesson 23 Solution Checks ===")

if isinstance(pinned_flag, tuple) and pinned_flag == ("pinned",):
    print("[PASS] Task 1: pinned_flag is a real 1-item tuple ('pinned',).")
else:
    print(f"[FAIL] Task 1: expected ('pinned',), got {pinned_flag!r} ({type(pinned_flag).__name__})")

if step_num == 3 and tool_name == "retry_api" and result == "timeout":
    print("[PASS] Task 2: Unpacked event tuple into step_num, tool_name, result.")
else:
    print(f"[FAIL] Task 2: got ({step_num!r}, {tool_name!r}, {result!r})")

if ok_tools == ["read_ticket", "check_db", "notify_oncall"]:
    print("[PASS] Task 3: Collected all 3 OK tools from audit_log.")
else:
    print(f"[FAIL] Task 3: got ok_tools={ok_tools!r}")

if numbered_lines == ["1. read_ticket", "2. check_db", "3. notify_oncall"]:
    print("[PASS] Task 4: Built numbered lines with enumerate(..., start=1).")
else:
    print(f"[FAIL] Task 4: got {numbered_lines!r}")
