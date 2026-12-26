# Lesson 16 Solution: for Loops & range()
# Reference solution using ONLY Modules 01-04 concepts.

# --- Task 1: Build a numbered step total ---
step_sum = 0
for n in range(1, 6):
    # range(1, 6) yields 1, 2, 3, 4, 5 (stops before 6)
    step_sum = step_sum + n

# --- Task 2: Compute total retry backoff seconds ---
backoff_total = 0
for delay in range(2, 11, 2):
    # step=2 produces even numbers: 2, 4, 6, 8, 10
    backoff_total = backoff_total + delay

# --- Task 3: Scan characters in a support ticket ---
ticket = "Error 503 on DB! Retry 2x!!"
digit_count = 0
exclaim_count = 0
for char in ticket:
    if char in "0123456789":
        digit_count = digit_count + 1
    elif char == "!":
        exclaim_count = exclaim_count + 1

# --- Task 4: Build a countdown label ---
countdown_text = ""
for num in range(3, 0, -1):
    # Negative step counts down: 3, 2, 1 (stops before 0)
    countdown_text = countdown_text + f"{num}-"

# ================= CHECKS =================
print("=== Lesson 16 Solution Checks ===")

if step_sum == 15:
    print("[PASS] Task 1: step_sum is 15 (1+2+3+4+5).")
else:
    print(f"[FAIL] Task 1: expected step_sum == 15, got {step_sum}.")

if backoff_total == 30:
    print("[PASS] Task 2: backoff_total is 30 (2+4+6+8+10).")
else:
    print(f"[FAIL] Task 2: expected backoff_total == 30, got {backoff_total}.")

if digit_count == 4 and exclaim_count == 3:
    print("[PASS] Task 3: found 4 digits (5,0,3,2) and 3 '!' marks.")
else:
    print(f"[FAIL] Task 3: expected digits=4, '!'=3; got digits={digit_count}, '!'={exclaim_count}.")

if countdown_text == "3-2-1-":
    print("[PASS] Task 4: countdown_text is '3-2-1-'.")
else:
    print(f"[FAIL] Task 4: expected '3-2-1-', got {countdown_text!r}.")
