# Lesson 20 Exercise: Interactive CLI Loops
# This exercise simulates user turns in string variables so automated checks run instantly!
# Complete each # TODO section using ONLY Modules 01-04 concepts.

# --- Task 1: Process a scripted interactive session with while True ---
# Simulated inputs:
#   Turn 1: ""             -> blank, reject (rejected_count += 1, continue)
#   Turn 2: "   "          -> blank, reject (rejected_count += 1, continue)
#   Turn 3: "503 checkout" -> valid ticket (accepted_count += 1)
#   Turn 4: "QUIT"         -> exit command (set exited_cleanly = True, break)
turn_num = 0
accepted_count = 0
rejected_count = 0
exited_cleanly = False

# TODO: Write a while True: loop that:
#   - increments turn_num += 1 at the top
#   - picks current_input from turn 1..4 ("" / "   " / "503 checkout" / "QUIT")
#   - strips whitespace into cleaned = current_input.strip()
#   - if cleaned.lower() == "q" or cleaned.lower() == "quit": set exited_cleanly = True and break
#   - if cleaned == "": increment rejected_count += 1 and continue
#   - otherwise increment accepted_count += 1


# --- Task 2: Validate numeric retry strings safely with .isdigit() ---
# Check 4 candidate strings: "abc", "-2", "0", "4"
# Count how many are valid whole numbers from 1 to 5 (expected: valid_count == 1, last_valid == 4).
valid_count = 0
last_valid = None

for idx in range(1, 5):
    if idx == 1:
        raw = "abc"
    elif idx == 2:
        raw = "-2"
    elif idx == 3:
        raw = "0"
    else:
        raw = "4"

    # TODO: Use raw.isdigit() and 1 <= int(raw) <= 5 to update valid_count and last_valid


# ================= CHECKS (do not edit below) =================
print("=== Lesson 20 Exercise Checks ===")

if turn_num == 0:
    print("[TODO] Task 1: turn_num is still 0. Complete the while True session loop.")
elif exited_cleanly and accepted_count == 1 and rejected_count == 2 and turn_num == 4:
    print("[PASS] Task 1: rejected 2 blank tickets, accepted 1 ticket, exited cleanly on 'QUIT'.")
else:
    print(
        f"[FAIL] Task 1: expected exited=True, accepted=1, rejected=2, turn_num=4; "
        f"got exited={exited_cleanly}, accepted={accepted_count}, rejected={rejected_count}, turn_num={turn_num}."
    )

if last_valid is None and valid_count == 0:
    print("[TODO] Task 2: valid_count is still 0. Complete the .isdigit() validation check.")
elif valid_count == 1 and last_valid == 4:
    print("[PASS] Task 2: only '4' passed the safe 1-5 numeric check.")
else:
    print(f"[FAIL] Task 2: expected valid_count=1, last_valid=4; got valid_count={valid_count}, last_valid={last_valid}.")
