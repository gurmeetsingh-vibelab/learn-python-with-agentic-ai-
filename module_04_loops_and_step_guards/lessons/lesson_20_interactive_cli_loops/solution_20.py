# Lesson 20 Solution: Interactive CLI Loops
# Reference solution using ONLY Modules 01-04 concepts.

# --- Task 1: Process a scripted interactive session with while True ---
turn_num = 0
accepted_count = 0
rejected_count = 0
exited_cleanly = False

while True:
    turn_num += 1
    if turn_num == 1:
        current_input = ""
    elif turn_num == 2:
        current_input = "   "
    elif turn_num == 3:
        current_input = "503 checkout"
    else:
        current_input = "QUIT"

    cleaned = current_input.strip()

    if cleaned.lower() == "q" or cleaned.lower() == "quit":
        exited_cleanly = True
        break

    if cleaned == "":
        rejected_count += 1
        continue

    accepted_count += 1

# --- Task 2: Validate numeric retry strings safely with .isdigit() ---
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

    if raw.isdigit():
        num = int(raw)
        if 1 <= num <= 5:
            valid_count += 1
            last_valid = num

# ================= CHECKS =================
print("=== Lesson 20 Solution Checks ===")

if exited_cleanly and accepted_count == 1 and rejected_count == 2 and turn_num == 4:
    print("[PASS] Task 1: rejected 2 blank tickets, accepted 1 ticket, exited cleanly on 'QUIT'.")
else:
    print(
        f"[FAIL] Task 1: expected exited=True, accepted=1, rejected=2, turn_num=4; "
        f"got exited={exited_cleanly}, accepted={accepted_count}, rejected={rejected_count}, turn_num={turn_num}."
    )

if valid_count == 1 and last_valid == 4:
    print("[PASS] Task 2: only '4' passed the safe 1-5 numeric check.")
else:
    print(f"[FAIL] Task 2: expected valid_count=1, last_valid=4; got valid_count={valid_count}, last_valid={last_valid}.")
