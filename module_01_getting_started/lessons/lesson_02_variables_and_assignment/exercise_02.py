# Lesson 02 Exercise: Configure & Advance an Agent
# Goal: Practice variables, =, snake_case, ALL_CAPS constants, and updating variables.
#
# Run this file with:
#   python3 module_01_getting_started/lessons/lesson_02_variables_and_assignment/exercise_02.py

# Step 1: Create a constant named MAX_RETRIES set to 3.
# TODO: Replace 0 with 3.
MAX_RETRIES = 0

# Step 2: Create a snake_case variable named agent_name set to "BillingHelper".
# TODO: Replace "TODO" with "BillingHelper".
agent_name = "TODO"

# Step 3: Create a snake_case variable named model_name set to "mini-agent-2".
# TODO: Replace "TODO" with "mini-agent-2".
model_name = "TODO"

# Step 4: Start step_count at 0, then update it TWICE so it becomes 2.
# (Hint: use step_count = step_count + 1)
step_count = 0
# TODO: Update step_count to add 1, then add 1 again below.


# Step 5: Print a quick summary using print("Label:", value).
print("Agent:", agent_name)
print("Model:", model_name)
print("Max retries:", MAX_RETRIES)
print("Steps completed:", step_count)

# === AUTO-CHECK (Uses concepts from later modules — do not worry about this code yet!) ===
print()
print("--- Exercise Self-Check ---")
checks = [
    ("Step 1 (MAX_RETRIES == 3)", MAX_RETRIES, 3, 0),
    ("Step 2 (agent_name)", agent_name, "BillingHelper", "TODO"),
    ("Step 3 (model_name)", model_name, "mini-agent-2", "TODO"),
    ("Step 4 (step_count == 2)", step_count, 2, 0),
]
for label, actual, expected, todo_val in checks:
    if actual == todo_val:
        print("[TODO]", label)
    elif actual == expected:
        print("[PASS]", label)
    else:
        print("[FAIL]", label, "| Expected:", expected, "| Got:", actual)
