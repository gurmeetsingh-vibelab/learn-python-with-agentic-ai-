# Lesson 05 Example: Interactive Token & API Cost Estimator
# Concepts: input(), why input() is ALWAYS str, int(), float(), str(), bool().
#
# Run interactively:
#   python3 module_01_getting_started/lessons/lesson_05_user_input_and_type_casting/example_05.py
# Or pipe sample inputs quickly:
#   printf "SupportBot\n800\n0.004\n" | python3 module_01_getting_started/lessons/lesson_05_user_input_and_type_casting/example_05.py

print("=== INTERACTIVE TOKEN COST ESTIMATOR ===")

# Step 1: Ask the user for text input (always returns a str!).
agent_name = input("Enter agent name: ")
raw_chars = input("Enter prompt character count: ")
raw_rate = input("Enter rate per 1,000 tokens (USD): ")

# Step 2: Prove that input() ALWAYS returns str — even when you type numbers!
print()
print("Type of raw_chars:", type(raw_chars))
print("Type of raw_rate:", type(raw_rate))

# Step 3: Cast (convert) text into numbers before doing math!
prompt_chars = int(raw_chars)
rate_per_1k = float(raw_rate)

# Step 4: Do the token and cost math using what you learned in Lesson 04.
estimated_tokens = prompt_chars // 4
estimated_cost = (estimated_tokens / 1000) * rate_per_1k

# Step 5: Convert a number back to str when you want to inspect it as text.
tokens_as_text = str(estimated_tokens)

# Step 6: Convert values to bool to see what counts as "empty/zero" vs "present".
has_agent_name = bool(agent_name)
has_tokens = bool(estimated_tokens)

print()
print("=== ESTIMATE SUMMARY ===")
print("Agent:", agent_name, "| has name?:", has_agent_name)
print("Estimated tokens:", estimated_tokens, "| as str type:", type(tokens_as_text))
print("Has tokens?:", has_tokens)
print("Rate per 1k tokens:", rate_per_1k)
print("Estimated cost (USD):", round(estimated_cost, 6))
