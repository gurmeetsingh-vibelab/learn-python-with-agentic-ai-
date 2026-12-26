# Solution 07: Joining and Repeating Strings
# Uses ONLY concepts from Lessons 01–07 (zero forward references).

# Task 1: Repeat "=" 30 times
divider = "=" * 30

# Task 2: Concatenate prefix, space, and suffix
agent_prefix = "Billing"
agent_suffix = "Agent"
agent_label = agent_prefix + " " + agent_suffix

# Task 3: Convert int to str before concatenating with +
retry_limit = 3
retry_rule = "Retry limit: " + str(retry_limit) + " attempts"

# Task 4: Parenthesized multi-line string joining (no commas!)
instruction = (
    "Be polite. "
    "Cite the policy ID. "
    "Keep answers brief."
)

# Task 5: Combine the prompt parts, measure length, and estimate tokens
full_prompt = agent_label + "\n" + retry_rule + "\n" + instruction
char_count = len(full_prompt)
approx_tokens = char_count // 4

print(divider)
print(full_prompt)
print(divider)
print("Characters:", char_count)
print("Estimated tokens:", approx_tokens)
