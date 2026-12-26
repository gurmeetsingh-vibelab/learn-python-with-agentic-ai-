# Lesson 16 Exercise: for Loops & range()
# Complete each # TODO section using ONLY Modules 01-04 concepts (for, range, strings, if).
# Run this file until every check at the bottom prints [PASS]!

# --- Task 1: Build a numbered step total ---
# Use range(1, 6) to add the numbers 1, 2, 3, 4, 5 into step_sum.
step_sum = 0
# TODO: Write a for loop with range(1, 6) that updates step_sum = step_sum + n


# --- Task 2: Compute total retry backoff seconds ---
# Use range(2, 11, 2) to add even delays (2, 4, 6, 8, 10) into backoff_total.
backoff_total = 0
# TODO: Write a for loop with range(2, 11, 2) that updates backoff_total = backoff_total + delay


# --- Task 3: Scan characters in a support ticket ---
# Loop over every character in ticket and count:
#   - digit_count: characters in "0123456789"
#   - exclaim_count: characters equal to "!"
ticket = "Error 503 on DB! Retry 2x!!"
digit_count = 0
exclaim_count = 0
# TODO: Write a for loop over ticket and update digit_count and exclaim_count


# --- Task 4: Build a countdown label ---
# Use range(3, 0, -1) to build countdown_text == "3-2-1-"
countdown_text = ""
# TODO: Write a for loop with range(3, 0, -1) that appends f"{num}-" to countdown_text


# ================= CHECKS (do not edit below) =================
print("=== Lesson 16 Exercise Checks ===")

if step_sum == 0:
    print("[TODO] Task 1: step_sum is still 0. Use range(1, 6).")
elif step_sum == 15:
    print("[PASS] Task 1: step_sum is 15 (1+2+3+4+5).")
else:
    print(f"[FAIL] Task 1: expected step_sum == 15, got {step_sum}.")

if backoff_total == 0:
    print("[TODO] Task 2: backoff_total is still 0. Use range(2, 11, 2).")
elif backoff_total == 30:
    print("[PASS] Task 2: backoff_total is 30 (2+4+6+8+10).")
else:
    print(f"[FAIL] Task 2: expected backoff_total == 30, got {backoff_total}.")

if digit_count == 0 and exclaim_count == 0:
    print("[TODO] Task 3: digit_count and exclaim_count are still 0.")
elif digit_count == 4 and exclaim_count == 3:
    print("[PASS] Task 3: found 4 digits (5,0,3,2) and 3 '!' marks.")
else:
    print(f"[FAIL] Task 3: expected digits=4, '!'=3; got digits={digit_count}, '!'={exclaim_count}.")

if countdown_text == "":
    print("[TODO] Task 4: countdown_text is still empty. Use range(3, 0, -1).")
elif countdown_text == "3-2-1-":
    print("[PASS] Task 4: countdown_text is '3-2-1-'.")
else:
    print(f"[FAIL] Task 4: expected '3-2-1-', got {countdown_text!r}.")
