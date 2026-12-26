# Lesson 17 Example: while Loops & Counters
# Agentic AI Tie-In: Hard max_steps ceiling & API budget guard

AGENT_NAME = "BudgetGuard"
MAX_STEPS = 4
COST_PER_STEP = 0.015

step = 1
budget_remaining = 0.05

print(f"=== {AGENT_NAME}: Bounded Run (max_steps={MAX_STEPS}, budget=${budget_remaining:.3f}) ===")

# 1. Both guards must stay True for the agent to take another step
while step <= MAX_STEPS and budget_remaining >= COST_PER_STEP:
    budget_remaining -= COST_PER_STEP
    print(f"Step {step}/{MAX_STEPS}: spent ${COST_PER_STEP:.3f} | remaining ${budget_remaining:.3f}")
    step += 1  # CRITICAL: always advance the counter to prevent an infinite loop

steps_taken = step - 1
print(f"\nStopped after {steps_taken} step(s). Remaining budget: ${budget_remaining:.3f}")

if budget_remaining < COST_PER_STEP:
    print("Guard reason: budget too low for another step.")
else:
    print("Guard reason: reached max_steps ceiling.")

# 2. Counting down a cooldown timer with -=
cooldown_seconds = 3
print("\nCooldown before next run:")
while cooldown_seconds > 0:
    print(f"  waiting... {cooldown_seconds}s left")
    cooldown_seconds -= 1
print("  ready!")
