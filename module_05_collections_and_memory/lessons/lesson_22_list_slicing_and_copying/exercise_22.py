# Lesson 22 Exercise: List Slicing, Copying & .join()
# Complete each # TODO section using ONLY Modules 01-04 + Lessons 21-22 concepts.
# Do NOT use tuples, dicts, sets, def, try/except, import, or comprehensions.
# Run this file until every check at the bottom prints [PASS]!

history = [
    "[SYS] Safe helper",
    "u1: hi",
    "a1: hello",
    "u2: 503 error",
    "a2: checking",
    "u3: ETA?",
]

# --- Task 1: Keep the pinned system prompt + last 2 conversation messages ---
# Use chained slicing: [history[0]] + history[1:][-2:]
pinned_window = []
# TODO: Build pinned_window with index 0 pinned plus the last 2 non-system items.


# --- Task 2: Avoid the -0: trap ---
# Given keep_last = 0, build safe_recent so it is [] when keep_last == 0,
# or history[1:][-keep_last:] when keep_last > 0.
keep_last = 0
safe_recent = ["not-done"]
# TODO: Use an if/else guard so keep_last == 0 produces [].


# --- Task 3: Make an independent copy before modifying ---
# Copy history into draft using .copy() (NOT draft = history!),
# then append "a3: resolved" to draft. history must remain 6 items long.
draft = []
# TODO: Copy history with .copy() and append "a3: resolved" to draft.


# --- Task 4: Join a list into one display string ---
# Join ["open", "triaged", "resolved"] with " -> " into pipeline_text.
stages = ["open", "triaged", "resolved"]
pipeline_text = ""
# TODO: Use " -> ".join(stages) to set pipeline_text.


# ================= CHECKS (do not edit below) =================
print("=== Lesson 22 Exercise Checks ===")

if pinned_window == []:
    print("[TODO] Task 1: pinned_window is still empty.")
elif pinned_window == ["[SYS] Safe helper", "a2: checking", "u3: ETA?"]:
    print("[PASS] Task 1: pinned_window keeps system prompt + last 2 messages.")
else:
    print(f"[FAIL] Task 1: got {pinned_window!r}")

if safe_recent == ["not-done"]:
    print("[TODO] Task 2: safe_recent has not been updated yet.")
elif safe_recent == []:
    print("[PASS] Task 2: Avoided the -0: trap cleanly.")
else:
    print(f"[FAIL] Task 2: expected [], got {safe_recent!r}")

if draft == []:
    print("[TODO] Task 3: draft is still empty.")
elif len(history) == 6 and len(draft) == 7 and draft[-1] == "a3: resolved" and draft is not history:
    print("[PASS] Task 3: draft is an independent copy; history stayed intact.")
else:
    print(f"[FAIL] Task 3: len(history)={len(history)}, len(draft)={len(draft)}")

if pipeline_text == "":
    print("[TODO] Task 4: pipeline_text is still empty.")
elif pipeline_text == "open -> triaged -> resolved":
    print("[PASS] Task 4: pipeline_text joined cleanly.")
else:
    print(f"[FAIL] Task 4: got {pipeline_text!r}")
