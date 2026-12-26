# Exercise 07: Joining and Repeating Strings
# Complete each TODO using ONLY concepts from Lessons 01–07 (no f-strings, no methods).

# TODO 1: Build a divider banner of 30 "=" characters using *
divider = ""

# TODO 2: Join agent_prefix and agent_suffix with a single space " " using +
agent_prefix = "Billing"
agent_suffix = "Agent"
agent_label = ""

# TODO 3: Build a single-line rule using str() and +:
#         "Retry limit: 3 attempts"
retry_limit = 3
retry_rule = ""

# TODO 4: Use parenthesized multi-line string joining (NO commas!) so instruction equals:
#         "Be polite. Cite the policy ID. Keep answers brief."
instruction = ""

# TODO 5: Assemble full_prompt as:
#         agent_label + "\n" + retry_rule + "\n" + instruction
#         Then calculate char_count using len() and approx_tokens using // 4
full_prompt = ""
char_count = 0
approx_tokens = 0

print(divider)
print(full_prompt)
print(divider)
print("Characters:", char_count)
print("Estimated tokens:", approx_tokens)

# === AUTO-CHECK (Uses 'if' — taught in Module 03!) ===
expected_divider = "=============================="
expected_label = "Billing Agent"
expected_retry = "Retry limit: 3 attempts"
expected_instruction = "Be polite. Cite the policy ID. Keep answers brief."
expected_prompt = expected_label + "\n" + expected_retry + "\n" + expected_instruction
expected_chars = len(expected_prompt)
expected_tokens = expected_chars // 4

print("\n--- AUTO-CHECK RESULTS ---")
if divider == "":
    print("[TODO] Task 1: divider")
elif divider == expected_divider:
    print("[PASS] Task 1: divider")
else:
    print("[FAIL] Task 1: expected 30 '=' characters")

if agent_label == "":
    print("[TODO] Task 2: agent_label")
elif agent_label == expected_label:
    print("[PASS] Task 2: agent_label")
else:
    print("[FAIL] Task 2: expected ->", expected_label)

if retry_rule == "":
    print("[TODO] Task 3: retry_rule")
elif retry_rule == expected_retry:
    print("[PASS] Task 3: retry_rule")
else:
    print("[FAIL] Task 3: expected ->", expected_retry)

if instruction == "":
    print("[TODO] Task 4: instruction")
elif instruction == expected_instruction:
    print("[PASS] Task 4: instruction")
else:
    print("[FAIL] Task 4: expected ->", expected_instruction)

if full_prompt == "" and char_count == 0 and approx_tokens == 0:
    print("[TODO] Task 5: full_prompt, char_count, approx_tokens")
elif full_prompt == expected_prompt and char_count == expected_chars and approx_tokens == expected_tokens:
    print("[PASS] Task 5: full_prompt, char_count, approx_tokens")
else:
    print("[FAIL] Task 5: check full_prompt, len(), and // 4")
