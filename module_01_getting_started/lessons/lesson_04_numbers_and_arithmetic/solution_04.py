# Lesson 04 Reference Solution: Token Estimate & API Cost Math
# Pure Lesson 04 solution: arithmetic operators, parentheses, and round().

# Given values:
prompt_chars = 900
reply_chars = 350
rate_per_1k = 0.004
starting_budget = 2.00

# Step 1: Input tokens via floor division.
input_tokens = prompt_chars // 4

# Step 2: Remainder characters for reply_chars divided by 4.
reply_leftover = reply_chars % 4

# Step 3: Output tokens via floor division.
output_tokens = reply_chars // 4

# Step 4: Total tokens.
total_tokens = input_tokens + output_tokens

# Step 5: Cost for one run.
single_run_cost = (total_tokens / 1000) * rate_per_1k

# Step 6: Remaining budget after 250 runs.
remaining_budget = starting_budget - (single_run_cost * 250)

# Step 7: Exponential retry wait.
retry_wait = 2 ** 4

# Step 8: Rounded remaining budget.
rounded_remaining = round(remaining_budget, 2)

print("Input tokens:", input_tokens)
print("Output tokens:", output_tokens, "| leftover chars:", reply_leftover)
print("Total tokens:", total_tokens)
print("Single run cost:", round(single_run_cost, 6))
print("Remaining budget after 250 runs:", rounded_remaining)
print("Retry wait (2 ** 4):", retry_wait)
