# Lesson 04 Example: Estimating Tokens & API Cost with Arithmetic
# Concepts: +, -, *, /, //, %, **, order of operations (PEMDAS), and round().

# Step 1: Constants for our simulated model pricing (USD per 1,000 tokens).
CHARS_PER_TOKEN = 4
INPUT_RATE_PER_1K = 0.0025
OUTPUT_RATE_PER_1K = 0.01

# Step 2: Character counts for a prompt and the agent's reply.
prompt_chars = 650
reply_chars = 410
total_chars = prompt_chars + reply_chars

# Step 3: Token estimation using floor division (//) and remainder (%).
input_tokens = prompt_chars // CHARS_PER_TOKEN
input_leftover_chars = prompt_chars % CHARS_PER_TOKEN
output_tokens = reply_chars // CHARS_PER_TOKEN
output_leftover_chars = reply_chars % CHARS_PER_TOKEN
total_tokens = input_tokens + output_tokens

# Step 4: API cost math using division (/), multiplication (*), and parentheses.
input_cost = (input_tokens / 1000) * INPUT_RATE_PER_1K
output_cost = (output_tokens / 1000) * OUTPUT_RATE_PER_1K
total_cost = input_cost + output_cost

# Step 5: Compute remaining daily budget with subtraction (-) and exponentiation (**).
daily_budget = 1.00
runs_per_day = 500
projected_daily_cost = total_cost * runs_per_day
budget_left = daily_budget - projected_daily_cost

# Retry backoff preview: 2 ** 3 means 2 * 2 * 2 = 8 seconds.
retry_backoff_seconds = 2 ** 3

# Step 6: Print results (raw vs. rounded for clean currency display).
print("=== TOKEN ESTIMATE ===")
print("Total characters:", total_chars)
print("Input tokens:", input_tokens, "| leftover chars:", input_leftover_chars)
print("Output tokens:", output_tokens, "| leftover chars:", output_leftover_chars)
print("Total tokens:", total_tokens)

print()
print("=== API COST ESTIMATE (USD) ===")
print("Input cost (raw):", input_cost)
print("Output cost (raw):", output_cost)
print("Total cost (raw):", total_cost)
print("Total cost (6 decimals):", round(total_cost, 6))

print()
print("=== DAILY PROJECTION ===")
print("Projected cost for 500 runs:", round(projected_daily_cost, 4))
print("Remaining daily budget:", round(budget_left, 4))
print("Backoff after 3 retries (seconds):", retry_backoff_seconds)
