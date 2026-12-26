# Lesson 18 Solution: break, continue & Loop else
# Reference solution using ONLY concepts up to Lesson 18.

# --- Task 1: Skip empty/noise turns & break on RESOLVED ---
turn_1 = "  "
turn_2 = "[NOISE] ping"
turn_3 = "Checked API logs"
turn_4 = "RESOLVED: service restored"

max_steps = 4
step = 0
valid_turns = 0
outcome = "pending"

while step < max_steps:
    step += 1  # Always update counter BEFORE any continue!

    if step == 1:
        current = turn_1
    elif step == 2:
        current = turn_2
    elif step == 3:
        current = turn_3
    else:
        current = turn_4

    if current.strip() == "" or current.startswith("[NOISE]"):
        continue

    valid_turns += 1
    if "RESOLVED" in current:
        outcome = "resolved"
        break
else:
    outcome = "escalated"

# --- Task 2: for ... else escalation ---
alert_line = "minor latency warning"
has_bang = None

for char in alert_line:
    if char == "!":
        has_bang = True
        break
else:
    has_bang = False

# ================= CHECKS =================
print("=== Lesson 18 Solution Checks ===")

if outcome == "resolved" and valid_turns == 2 and step == 4:
    print("[PASS] Task 1: skipped 2 noisy turns, processed 2 valid turns, broke at step 4.")
else:
    print(f"[FAIL] Task 1: expected outcome='resolved', valid_turns=2, step=4; got outcome={outcome!r}, valid_turns={valid_turns}, step={step}.")

if has_bang is False:
    print("[PASS] Task 2: for ... else correctly set has_bang = False.")
else:
    print(f"[FAIL] Task 2: expected has_bang=False, got {has_bang!r}.")
