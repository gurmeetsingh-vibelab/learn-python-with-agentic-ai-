# Lesson 07: Joining and Repeating Strings
# Agentic AI tie-in: assembling multi-part prompts and clean divider banners

# 1. String repetition (*) builds clean divider banners
banner = "=" * 44
thin_line = "-" * 44
print(banner)
print("SUPPORT AGENT PROMPT ASSEMBLER")
print(banner)

# 2. String concatenation (+) joins smaller pieces into one string
role_header = "ROLE: " + "Customer Support Agent"
user_name = "Priya"
greeting = "Hello, " + user_name + "!"
print(role_header)
print(greeting)

# 3. Convert numbers with str() before joining with +
max_steps = 4
step_rule = "Max tool steps allowed: " + str(max_steps)
print(step_rule)

# 4. Parenthesized multi-line string joining (NO commas between lines!)
system_instruction = (
    "You are a concise technical support assistant. "
    "Answer in two short sentences. "
    "Never invent billing numbers or policy links."
)

user_ticket = "My invoice PDF will not download after updating my card."

# 5. Assemble the full prompt with + and \n
full_prompt = (
    "SYSTEM:\n"
    + system_instruction
    + "\n"
    + thin_line
    + "\n"
    + "USER:\n"
    + user_ticket
)

print(full_prompt)
print(banner)

# 6. len() counts every character (letters, spaces, punctuation, and \n)
char_count = len(full_prompt)
approx_tokens = char_count // 4
print("Total characters:", char_count)
print("Estimated tokens (~4 chars/token):", approx_tokens)
