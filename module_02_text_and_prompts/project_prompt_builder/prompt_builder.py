# Mini-Project 02: Prompt Template Builder & Input Cleaner
# Uses ONLY concepts from Modules 01–02 (zero forward references).

PRICE_PER_MILLION_INPUT = 0.15
MODEL_NAME = "agent-mini-1"
BANNER = "=" * 52
DIVIDER = "-" * 52

print(BANNER)
print("PROMPT TEMPLATE BUILDER & INPUT CLEANER")
print(BANNER)

raw_agent_name = input("Agent name: ")
raw_email = input("Customer email: ")
raw_message = input("Support ticket message: ")
max_chars = int(input("Max message characters (e.g. 80): "))

# Clean messy inputs without mutating the originals
clean_agent = raw_agent_name.strip().title()
clean_email = raw_email.strip().lower()
clean_message = raw_message.strip().replace("!!", ".").replace("  ", " ")
error_hits = clean_message.lower().count("error")

# Safely truncate oversized message text to the character budget
safe_message = clean_message[:max_chars]

# Build the final multi-part prompt with literal JSON braces {{ }}
full_prompt = (
    f"SYSTEM: You are {clean_agent} running on {MODEL_NAME}.\n"
    f'Respond ONLY in JSON: {{"sender": "{clean_email}", "category": "support", "reply": "..."}}\n'
    f"{DIVIDER}\n"
    f"USER: {safe_message}"
)

# Calculate prompt length, approximate tokens, and estimated input cost
prompt_chars = len(full_prompt)
est_tokens = prompt_chars // 4
est_cost = (est_tokens / 1_000_000) * PRICE_PER_MILLION_INPUT

print(f"\n{BANNER}")
print(f"Raw email repr : {raw_email!r}")
print(f"Clean email    : {clean_email}")
print(f"Cleaned length : {len(clean_message):,} -> Budgeted length: {len(safe_message):,}")
print(f"'error' count  : {error_hits}")
print(DIVIDER)
print(full_prompt)
print(DIVIDER)
print(f"{'Prompt chars':<14} | {prompt_chars:>10,}")
print(f"{'Est. tokens':<14} | {est_tokens:>10,}")
print(f"{'Est. cost USD':<14} | ${est_cost:>9.6f}")
print(BANNER)
