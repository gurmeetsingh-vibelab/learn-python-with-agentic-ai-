# Lesson 22 Solution: List Slicing, Copying & .join()
# Reference solution using ONLY Modules 01-04 + Lessons 21-22 concepts.

history = [
    "[SYS] Safe helper",
    "u1: hi",
    "a1: hello",
    "u2: 503 error",
    "a2: checking",
    "u3: ETA?",
]

# --- Task 1: Keep the pinned system prompt + last 2 conversation messages ---
pinned_window = [history[0]] + history[1:][-2:]

# --- Task 2: Avoid the -0: trap ---
keep_last = 0
if keep_last > 0:
    safe_recent = history[1:][-keep_last:]
else:
    safe_recent = []

# --- Task 3: Make an independent copy before modifying ---
draft = history.copy()
draft.append("a3: resolved")

# --- Task 4: Join a list into one display string ---
stages = ["open", "triaged", "resolved"]
pipeline_text = " -> ".join(stages)

# ================= CHECKS =================
print("=== Lesson 22 Solution Checks ===")

if pinned_window == ["[SYS] Safe helper", "a2: checking", "u3: ETA?"]:
    print("[PASS] Task 1: pinned_window keeps system prompt + last 2 messages.")
else:
    print(f"[FAIL] Task 1: got {pinned_window!r}")

if safe_recent == []:
    print("[PASS] Task 2: Avoided the -0: trap cleanly.")
else:
    print(f"[FAIL] Task 2: expected [], got {safe_recent!r}")

if len(history) == 6 and len(draft) == 7 and draft[-1] == "a3: resolved" and draft is not history:
    print("[PASS] Task 3: draft is an independent copy; history stayed intact.")
else:
    print(f"[FAIL] Task 3: len(history)={len(history)}, len(draft)={len(draft)}")

if pipeline_text == "open -> triaged -> resolved":
    print("[PASS] Task 4: pipeline_text joined cleanly.")
else:
    print(f"[FAIL] Task 4: got {pipeline_text!r}")
