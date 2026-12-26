# Lesson 04 Exercise: Token Estimate & API Cost Math
# Goal: Practice +, -, *, /, //, %, **, parentheses, and round().
#
# Run this file with:
#   python3 module_01_getting_started/lessons/lesson_04_numbers_and_arithmetic/exercise_04.py

# Given values (do not change these):
prompt_chars = 900
reply_chars = 350
rate_per_1k = 0.004
starting_budget = 2.00

# Step 1: Estimate input_tokens using floor division (prompt_chars // 4).
# TODO: Replace 0 with the expression.
input_tokens = 0

# Step 2: Find the leftover characters after dividing reply_chars by 4 using %.
# TODO: Replace -1 with the expression.
reply_leftover = -1

# Step 3: Estimate output_tokens using floor division (reply_chars // 4).
# TODO: Replace 0 with the expression.
output_tokens = 0

# Step 4: Add input_tokens and output_tokens to get total_tokens.
# TODO: Replace 0 with the expression.
total_tokens = 0

# Step 5: Compute single_run_cost = (total_tokens / 1000) * rate_per_1k.
# TODO: Replace 0.0 with the expression.
single_run_cost = 0.0

# Step 6: Compute remaining_budget = starting_budget - (single_run_cost * 250).
# TODO: Replace 0.0 with the expression.
remaining_budget = 0.0

# Step 7: Compute retry_wait = 2 ** 4 (wait time after 4 retry doublings).
# TODO: Replace 0 with the expression.
retry_wait = 0

# Step 8: Round remaining_budget to 2 decimal places.
# TODO: Replace 0.0 with round(remaining_budget, 2).
rounded_remaining = 0.0

print("Input tokens:", input_tokens)
print("Output tokens:", output_tokens, "| leftover chars:", reply_leftover)
print("Total tokens:", total_tokens)
print("Single run cost:", round(single_run_cost, 6))
print("Remaining budget after 250 runs:", rounded_remaining)
print("Retry wait (2 ** 4):", retry_wait)

# === AUTO-CHECK (Uses concepts from later modules — do not worry about this code yet!) ===
print()
print("--- Exercise Self-Check ---")
checks = [
    ("Step 1 (input_tokens == 225)", input_tokens, 225, 0),
    ("Step 2 (reply_leftover == 2)", reply_leftover, 2, -1),
    ("Step 3 (output_tokens == 87)", output_tokens, 87, 0),
    ("Step 4 (total_tokens == 312)", total_tokens, 312, 0),
    ("Step 5 (single_run_cost == 0.001248)", round(single_run_cost, 6), 0.001248, 0.0),
    ("Step 6 (remaining_budget == 1.688)", round(remaining_budget, 6), 1.688, 0.0),
    ("Step 7 (retry_wait == 16)", retry_wait, 16, 0),
    ("Step 8 (rounded_remaining == 1.69)", rounded_remaining, 1.69, 0.0),
]
for label, actual, expected, todo_val in checks:
    if actual == todo_val:
        print("[TODO]", label)
    elif actual == expected:
        print("[PASS]", label)
    else:
        print("[FAIL]", label, "| Expected:", expected, "| Got:", actual)
