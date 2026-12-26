# Lesson 38 Exercise: Reading Tracebacks & Debugging
# Complete each # TODO function using Modules 01-08 concepts.
# Run this file until every check at the bottom prints [PASS]!


# --- Task 1: Format a debug view using repr() ---
def debug_snapshot(value):
    """Return a string like "str: 'app.log\\n'" showing type name and repr(value)."""
    # TODO: Return f"{type(value).__name__}: {value!r}"
    return ""


# --- Task 2: Safely read a tool argument without KeyError / TypeError ---
def safe_get_arg(payload, key):
    """Return payload[key] if payload is a dict containing key; otherwise None."""
    # TODO: Check isinstance(payload, dict) and key in payload (or use .get)
    return "__TODO__"


# --- Task 3: Binary search for the first failing agent step ---
def find_first_bad_step(statuses):
    """Given booleans like [True, True, False, False], return index of first False (or None)."""
    # TODO: Use low, high, mid binary search to return the index of the first False
    return "__TODO__"


# --- Task 4: Detect back-to-back repeated tool calls (runaway loop) ---
def find_repeated_action_step(actions):
    """Return the 1-based step number where an action matches the previous step, else None."""
    # Example: ["read", "search", "search"] -> 3
    # TODO: Loop from index 1 to len(actions) - 1 and compare actions[i] == actions[i - 1]
    return "__TODO__"


# ================= CHECKS (do not edit below) =================
print("=== Lesson 38 Exercise Checks ===")

snap = debug_snapshot("app.log\n")
if snap == "":
    print("[TODO] Task 1: debug_snapshot returned ''.")
elif snap == "str: 'app.log\\n'":
    print("[PASS] Task 1: debug_snapshot revealed hidden newline with repr().")
else:
    print(f"[FAIL] Task 1: expected \"str: 'app.log\\\\n'\", got {snap!r}.")

r1 = safe_get_arg({"path": "app.log"}, "path")
r2 = safe_get_arg({"file": "app.log"}, "path")
r3 = safe_get_arg(None, "path")
if r1 == "__TODO__":
    print("[TODO] Task 2: safe_get_arg is not implemented yet.")
elif r1 == "app.log" and r2 is None and r3 is None:
    print("[PASS] Task 2: safe_get_arg handled valid dict, missing key, and None.")
else:
    print(f"[FAIL] Task 2: got ({r1!r}, {r2!r}, {r3!r}), expected ('app.log', None, None).")

b1 = find_first_bad_step([True, True, True, False, False])
b2 = find_first_bad_step([False, False])
b3 = find_first_bad_step([True, True, True])
if b1 == "__TODO__":
    print("[TODO] Task 3: find_first_bad_step is not implemented yet.")
elif b1 == 3 and b2 == 0 and b3 is None:
    print("[PASS] Task 3: find_first_bad_step found index 3, index 0, and None.")
else:
    print(f"[FAIL] Task 3: got ({b1!r}, {b2!r}, {b3!r}), expected (3, 0, None).")

l1 = find_repeated_action_step(["read", "search", "search", "finish"])
l2 = find_repeated_action_step(["read", "search", "finish"])
if l1 == "__TODO__":
    print("[TODO] Task 4: find_repeated_action_step is not implemented yet.")
elif l1 == 3 and l2 is None:
    print("[PASS] Task 4: find_repeated_action_step caught repeat at step 3 and allowed unique run.")
else:
    print(f"[FAIL] Task 4: got ({l1!r}, {l2!r}), expected (3, None).")
