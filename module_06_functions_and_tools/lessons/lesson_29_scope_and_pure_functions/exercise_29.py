# Lesson 29 Exercise: Scope & Pure Functions
# Complete each PURE function below. Do NOT use the 'global' keyword!


def next_step_state(current_step, max_steps):
    """Return (new_step, status) where status is 'limit_reached' if new_step >= max_steps else 'continue'."""
    # TODO: Compute new_step = current_step + 1 and return (new_step, status).
    return (0, "")


def add_memory_note(memory, note):
    """Return a NEW list containing everything in memory plus note, WITHOUT mutating memory."""
    # TODO: Use memory + [note] (not memory.append(note))!
    return []


def apply_policy_cap(cost, cap_usd):
    """Return (allowed_cost, capped) where capped is True when cost > cap_usd."""
    # TODO: If cost > cap_usd return (cap_usd, True); else return (cost, False).
    return (-1.0, False)


def format_replay_report(agent_name, steps_used, status):
    """Return '<agent_name> | steps=<steps_used> | status=<status>'."""
    # TODO: Return the formatted string using only parameters.
    return ""


# ================= CHECKS (do not edit below) =================
print("=== Lesson 29 Exercise Checks ===")

s1 = next_step_state(1, 3)
s2 = next_step_state(1, 3)
s3 = next_step_state(2, 3)
if s1 == (0, ""):
    print("[TODO] Task 1: next_step_state still returns (0, '').")
elif s1 == (2, "continue") and s2 == (2, "continue") and s3 == (3, "limit_reached"):
    print("[PASS] Task 1: next_step_state is pure and replayable.")
else:
    print(f"[FAIL] Task 1: got s1={s1}, s2={s2}, s3={s3}.")

base_mem = ["sys: hello"]
new_mem = add_memory_note(base_mem, "user: 503")
if new_mem == []:
    print("[TODO] Task 2: add_memory_note still returns [].")
elif base_mem == ["sys: hello"] and new_mem == ["sys: hello", "user: 503"]:
    print("[PASS] Task 2: add_memory_note returns a new list without mutating base_mem.")
else:
    print(f"[FAIL] Task 2: base_mem={base_mem}, new_mem={new_mem}.")

c1 = apply_policy_cap(0.45, 0.25)
c2 = apply_policy_cap(0.10, 0.25)
if c1 == (-1.0, False):
    print("[TODO] Task 3: apply_policy_cap still returns (-1.0, False).")
elif c1 == (0.25, True) and c2 == (0.10, False):
    print("[PASS] Task 3: apply_policy_cap enforces the budget cap cleanly.")
else:
    print(f"[FAIL] Task 3: got c1={c1}, c2={c2}.")

rep = format_replay_report("SupportAgent", 3, "resolved")
if rep == "":
    print("[TODO] Task 4: format_replay_report still returns ''.")
elif rep == "SupportAgent | steps=3 | status=resolved":
    print("[PASS] Task 4: format_replay_report formats explicitly passed state.")
else:
    print(f"[FAIL] Task 4: got {rep!r}.")
