# Mini-Project: Agent Startup & Token Cost Calculator
# Pure Module 01 script: only print(), comments, variables, constants, core types,
# arithmetic, round(), input(), and int()/float()/str()/bool().

# Constants (model pricing in USD per 1,000 tokens)
MODEL_NAME = "mini-agent-1"
CHARS_PER_TOKEN = 4
INPUT_RATE_PER_1K = 0.0025
OUTPUT_RATE_PER_1K = 0.01

# Startup banner & initial status
print("========================================")
print("   AGENT STARTUP & COST CALCULATOR")
print("========================================")
print("Model:", MODEL_NAME)
print("Strict mode:", True)
last_error = None
print("Last error:", last_error)
print()

# Collect user input (always comes back as str)
agent_name = input("Enter agent name: ")
prompt_chars = int(input("Enter prompt character count: "))
reply_chars = int(input("Enter expected reply character count: "))
runs_per_day = int(input("Enter planned runs per day: "))

# Token estimation
input_tokens = prompt_chars // CHARS_PER_TOKEN
output_tokens = reply_chars // CHARS_PER_TOKEN
total_tokens = input_tokens + output_tokens
has_prompt_tokens = bool(input_tokens)

# Cost calculations (USD)
input_cost = (input_tokens / 1000) * INPUT_RATE_PER_1K
output_cost = (output_tokens / 1000) * OUTPUT_RATE_PER_1K
cost_per_run = input_cost + output_cost
daily_cost = cost_per_run * runs_per_day

# Print final receipt
print()
print("--- AGENT COST RECEIPT ---")
print("Agent:", agent_name)
print("Model:", MODEL_NAME)
print("Input tokens:", input_tokens, "| non-empty?:", has_prompt_tokens)
print("Output tokens:", output_tokens)
print("Total tokens per run:", total_tokens)
print("Cost per run (USD):", round(cost_per_run, 6))
print("Daily runs:", runs_per_day)
print("Projected daily cost (USD):", round(daily_cost, 4))
print("Status:", "ONLINE")
print("========================================")
