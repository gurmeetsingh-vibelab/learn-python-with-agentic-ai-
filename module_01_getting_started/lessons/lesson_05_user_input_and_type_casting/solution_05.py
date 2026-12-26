# Lesson 05 Reference Solution: Practice User Input & Type Casting
# Pure Lesson 05 solution: input(), int(), float(), str(), bool(), arithmetic, round(), print().

# Step 1: Read the agent name (already a str).
agent_name = input("Agent name: ")

# Step 2: Read prompt character count and convert to int.
raw_chars = input("Prompt characters: ")
prompt_chars = int(raw_chars)

# Step 3: Read rate per 1,000 tokens and convert to float.
raw_rate = input("Rate per 1k tokens: ")
rate_per_1k = float(raw_rate)

# Step 4: Estimate tokens and cost.
estimated_tokens = prompt_chars // 4
estimated_cost = (estimated_tokens / 1000) * rate_per_1k

# Step 5: Convert token count to str.
tokens_text = str(estimated_tokens)

# Step 6: Convert token count to bool (False if 0, True if non-zero).
has_tokens = bool(estimated_tokens)

print()
print("Agent:", agent_name)
print("Estimated tokens:", estimated_tokens)
print("tokens_text type:", type(tokens_text))
print("has_tokens:", has_tokens)
print("Estimated cost (USD):", round(estimated_cost, 6))
