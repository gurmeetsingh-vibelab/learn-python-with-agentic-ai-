# Lesson 17 Solution: while Loops & Counters
# Reference solution using ONLY concepts up to Lesson 17.

# --- Task 1: Hard max_steps counter ---
max_steps = 5
step = 1
steps_run = 0
while step <= max_steps:
    steps_run += 1
    step += 1

# --- Task 2: API budget drain guard ---
budget = 0.10
step_cost = 0.03
paid_steps = 0
while budget >= step_cost:
    budget -= step_cost
    paid_steps += 1

# --- Task 3: Retry cooldown countdown ---
countdown = 4
ticks = 0
while countdown > 0:
    countdown -= 1
    ticks += 1

# ================= CHECKS =================
print("=== Lesson 17 Solution Checks ===")

if steps_run == 5 and step == 6:
    print("[PASS] Task 1: ran 5 steps and stopped safely at step == 6.")
else:
    print(f"[FAIL] Task 1: expected steps_run=5, step=6; got steps_run={steps_run}, step={step}.")

if paid_steps == 3 and round(budget, 2) == 0.01:
    print("[PASS] Task 2: ran 3 paid steps with $0.01 remaining.")
else:
    print(f"[FAIL] Task 2: expected paid_steps=3, budget≈0.01; got paid_steps={paid_steps}, budget={budget:.4f}.")

if ticks == 4 and countdown == 0:
    print("[PASS] Task 3: counted down 4 ticks to 0.")
else:
    print(f"[FAIL] Task 3: expected ticks=4, countdown=0; got ticks={ticks}, countdown={countdown}.")
