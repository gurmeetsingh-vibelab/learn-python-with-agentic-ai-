# Lesson 23 Exercise: Tuples & Unpacking
# Complete each # TODO section using ONLY Modules 01-04 + Lessons 21-23 concepts.
# Do NOT use dicts, sets, def, try/except, import, or comprehensions.
# Run this file until every check at the bottom prints [PASS]!

# --- Task 1: Create a 1-item tuple ---
# Store "pinned" inside a 1-item tuple called pinned_flag.
# Remember the trailing comma!
pinned_flag = None
# TODO: Set pinned_flag to a 1-item tuple containing "pinned".


# --- Task 2: Unpack a tuple in assignment ---
event = (3, "retry_api", "timeout")
step_num = 0
tool_name = ""
result = ""
# TODO: Unpack event into step_num, tool_name, result in one line.


# --- Task 3: Loop & unpack audit records ---
audit_log = [
    (1, "read_ticket", "ok"),
    (2, "check_db", "ok"),
    (3, "rollback", "blocked"),
    (4, "notify_oncall", "ok"),
]
ok_tools = []
# TODO: Loop with `for step, tool, outcome in audit_log:` and append tool
#       to ok_tools whenever outcome == "ok".


# --- Task 4: Use enumerate() with start=1 ---
# Build numbered_lines like ["1. read_ticket", "2. check_db", ...]
tools = ["read_ticket", "check_db", "notify_oncall"]
numbered_lines = []
# TODO: Use `for idx, name in enumerate(tools, start=1):` and append f"{idx}. {name}".


# ================= CHECKS (do not edit below) =================
print("=== Lesson 23 Exercise Checks ===")

if pinned_flag is None:
    print("[TODO] Task 1: pinned_flag is still None.")
elif isinstance(pinned_flag, tuple) and pinned_flag == ("pinned",):
    print("[PASS] Task 1: pinned_flag is a real 1-item tuple ('pinned',).")
else:
    print(f"[FAIL] Task 1: expected ('pinned',), got {pinned_flag!r} ({type(pinned_flag).__name__})")

if step_num == 0 and tool_name == "" and result == "":
    print("[TODO] Task 2: event has not been unpacked yet.")
elif step_num == 3 and tool_name == "retry_api" and result == "timeout":
    print("[PASS] Task 2: Unpacked event tuple into step_num, tool_name, result.")
else:
    print(f"[FAIL] Task 2: got ({step_num!r}, {tool_name!r}, {result!r})")

if ok_tools == []:
    print("[TODO] Task 3: ok_tools is still empty.")
elif ok_tools == ["read_ticket", "check_db", "notify_oncall"]:
    print("[PASS] Task 3: Collected all 3 OK tools from audit_log.")
else:
    print(f"[FAIL] Task 3: got ok_tools={ok_tools!r}")

if numbered_lines == []:
    print("[TODO] Task 4: numbered_lines is still empty.")
elif numbered_lines == ["1. read_ticket", "2. check_db", "3. notify_oncall"]:
    print("[PASS] Task 4: Built numbered lines with enumerate(..., start=1).")
else:
    print(f"[FAIL] Task 4: got {numbered_lines!r}")
