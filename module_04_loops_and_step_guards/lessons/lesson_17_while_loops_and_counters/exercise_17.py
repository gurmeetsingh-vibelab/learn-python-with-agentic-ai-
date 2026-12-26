# Lesson 17 Exercise: while Loops & Counters
# Complete each # TODO section using ONLY Modules 01-04 concepts (up to Lesson 17: while, +=, -=).
# Do NOT forget to update your loop counter inside each while loop!

# --- Task 1: Hard max_steps counter ---
# Run a while loop while step <= max_steps.
# Inside the loop: add 1 to steps_run and add 1 to step.
max_steps = 5
step = 1
steps_run = 0
# TODO: Write a while loop that updates steps_run += 1 and step += 1


# --- Task 2: API budget drain guard ---
# Run a while loop while budget >= step_cost.
# Inside the loop: subtract step_cost from budget and add 1 to paid_steps.
budget = 0.10
step_cost = 0.03
paid_steps = 0
# TODO: Write a while loop that updates budget -= step_cost and paid_steps += 1


# --- Task 3: Retry cooldown countdown ---
# Run a while loop while countdown > 0.
# Inside the loop: subtract 1 from countdown and add 1 to ticks.
countdown = 4
ticks = 0
# TODO: Write a while loop that updates countdown -= 1 and ticks += 1


# ================= CHECKS (do not edit below) =================
print("=== Lesson 17 Exercise Checks ===")

if steps_run == 0:
    print("[TODO] Task 1: steps_run is still 0. Complete the max_steps while loop.")
elif steps_run == 5 and step == 6:
    print("[PASS] Task 1: ran 5 steps and stopped safely at step == 6.")
else:
    print(f"[FAIL] Task 1: expected steps_run=5, step=6; got steps_run={steps_run}, step={step}.")

if paid_steps == 0:
    print("[TODO] Task 2: paid_steps is still 0. Complete the budget guard while loop.")
elif paid_steps == 3 and round(budget, 2) == 0.01:
    print("[PASS] Task 2: ran 3 paid steps with $0.01 remaining.")
else:
    print(f"[FAIL] Task 2: expected paid_steps=3, budget≈0.01; got paid_steps={paid_steps}, budget={budget:.4f}.")

if ticks == 0:
    print("[TODO] Task 3: ticks is still 0. Complete the countdown while loop.")
elif ticks == 4 and countdown == 0:
    print("[PASS] Task 3: counted down 4 ticks to 0.")
else:
    print(f"[FAIL] Task 3: expected ticks=4, countdown=0; got ticks={ticks}, countdown={countdown}.")
