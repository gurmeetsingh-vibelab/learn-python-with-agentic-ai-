# Lesson 18 Exercise: break, continue & Loop else
# Complete each # TODO section using ONLY concepts up to Lesson 18.
# Remember: ALWAYS increment step += 1 BEFORE continue!

# --- Task 1: Skip empty/noise turns & break on RESOLVED ---
# Given 4 simulated turns below:
#   - Skip blank turns (current.strip() == "") and "[NOISE]" turns using continue.
#   - For every valid turn, increment valid_turns += 1.
#   - If "RESOLVED" is in current, set outcome = "resolved" and break.
#   - Use while ... else to set outcome = "escalated" if never resolved.
turn_1 = "  "
turn_2 = "[NOISE] ping"
turn_3 = "Checked API logs"
turn_4 = "RESOLVED: service restored"

max_steps = 4
step = 0
valid_turns = 0
outcome = "pending"

# TODO: Write the while step < max_steps loop with step += 1 at the top, continue, break, and else:


# --- Task 2: for ... else escalation ---
# Scan alert_line character by character.
# If char == "!", set has_bang = True and break.
# Otherwise (in the for ... else branch), set has_bang = False.
alert_line = "minor latency warning"
has_bang = None

# TODO: Write the for ... else loop over alert_line


# ================= CHECKS (do not edit below) =================
print("=== Lesson 18 Exercise Checks ===")

if outcome == "pending":
    print("[TODO] Task 1: outcome is still 'pending'. Complete the while ... else loop.")
elif outcome == "resolved" and valid_turns == 2 and step == 4:
    print("[PASS] Task 1: skipped 2 noisy turns, processed 2 valid turns, broke at step 4.")
else:
    print(f"[FAIL] Task 1: expected outcome='resolved', valid_turns=2, step=4; got outcome={outcome!r}, valid_turns={valid_turns}, step={step}.")

if has_bang is None:
    print("[TODO] Task 2: has_bang is still None. Complete the for ... else loop.")
elif has_bang is False:
    print("[PASS] Task 2: for ... else correctly set has_bang = False.")
else:
    print(f"[FAIL] Task 2: expected has_bang=False, got {has_bang!r}.")
