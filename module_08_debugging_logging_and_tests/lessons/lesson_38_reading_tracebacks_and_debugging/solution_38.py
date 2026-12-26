# Lesson 38 Solution: Reading Tracebacks & Debugging
# Reference solution using Modules 01-08 concepts.


# --- Task 1: Format a debug view using repr() ---
def debug_snapshot(value):
    """Return a string like "str: 'app.log\\n'" showing type name and repr(value)."""
    return f"{type(value).__name__}: {value!r}"


# --- Task 2: Safely read a tool argument without KeyError / TypeError ---
def safe_get_arg(payload, key):
    """Return payload[key] if payload is a dict containing key; otherwise None."""
    if not isinstance(payload, dict):
        return None
    return payload.get(key)


# --- Task 3: Binary search for the first failing agent step ---
def find_first_bad_step(statuses):
    """Given booleans like [True, True, False, False], return index of first False (or None)."""
    low = 0
    high = len(statuses) - 1
    first_bad = None
    while low <= high:
        mid = (low + high) // 2
        if statuses[mid]:
            low = mid + 1
        else:
            first_bad = mid
            high = mid - 1
    return first_bad


# --- Task 4: Detect back-to-back repeated tool calls (runaway loop) ---
def find_repeated_action_step(actions):
    """Return the 1-based step number where an action matches the previous step, else None."""
    for index in range(1, len(actions)):
        if actions[index] == actions[index - 1]:
            return index + 1
    return None


# ================= CHECKS =================
print("=== Lesson 38 Solution Checks ===")

snap = debug_snapshot("app.log\n")
if snap == "str: 'app.log\\n'":
    print("[PASS] Task 1: debug_snapshot revealed hidden newline with repr().")
else:
    print(f"[FAIL] Task 1: expected \"str: 'app.log\\\\n'\", got {snap!r}.")

r1 = safe_get_arg({"path": "app.log"}, "path")
r2 = safe_get_arg({"file": "app.log"}, "path")
r3 = safe_get_arg(None, "path")
if r1 == "app.log" and r2 is None and r3 is None:
    print("[PASS] Task 2: safe_get_arg handled valid dict, missing key, and None.")
else:
    print(f"[FAIL] Task 2: got ({r1!r}, {r2!r}, {r3!r}), expected ('app.log', None, None).")

b1 = find_first_bad_step([True, True, True, False, False])
b2 = find_first_bad_step([False, False])
b3 = find_first_bad_step([True, True, True])
if b1 == 3 and b2 == 0 and b3 is None:
    print("[PASS] Task 3: find_first_bad_step found index 3, index 0, and None.")
else:
    print(f"[FAIL] Task 3: got ({b1!r}, {b2!r}, {b3!r}), expected (3, 0, None).")

l1 = find_repeated_action_step(["read", "search", "search", "finish"])
l2 = find_repeated_action_step(["read", "search", "finish"])
if l1 == 3 and l2 is None:
    print("[PASS] Task 4: find_repeated_action_step caught repeat at step 3 and allowed unique run.")
else:
    print(f"[FAIL] Task 4: got ({l1!r}, {l2!r}), expected (3, None).")
