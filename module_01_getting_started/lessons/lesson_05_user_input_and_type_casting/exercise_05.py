# Lesson 05 Exercise: Practice User Input & Type Casting
# Goal: Practice input(), int(), float(), str(), and bool().
#
# Run this file with:
#   python3 module_01_getting_started/lessons/lesson_05_user_input_and_type_casting/exercise_05.py
# Or pipe sample answers:
#   printf "OpsAgent\n1200\n0.005\n" | python3 module_01_getting_started/lessons/lesson_05_user_input_and_type_casting/exercise_05.py

# Step 1: Read the agent name from the user using input("Agent name: ").
# TODO: Replace "TODO" with input("Agent name: ").
agent_name = "TODO"

# Step 2: Read prompt character count as text, then convert it with int().
# TODO: Replace "0" with input("Prompt characters: ").
raw_chars = "0"
# TODO: Convert raw_chars to an int using int(raw_chars).
prompt_chars = 0

# Step 3: Read cost per 1,000 tokens as text, then convert it with float().
# TODO: Replace "0.0" with input("Rate per 1k tokens: ").
raw_rate = "0.0"
# TODO: Convert raw_rate to a float using float(raw_rate).
rate_per_1k = 0.0

# Step 4: Estimate tokens (prompt_chars // 4) and cost.
estimated_tokens = prompt_chars // 4
estimated_cost = (estimated_tokens / 1000) * rate_per_1k

# Step 5: Convert estimated_tokens to a str using str(estimated_tokens).
# TODO: Replace 0 with str(estimated_tokens).
tokens_text = 0

# Step 6: Convert estimated_tokens to a bool using bool(estimated_tokens).
# TODO: Replace None with bool(estimated_tokens).
has_tokens = None

print()
print("Agent:", agent_name)
print("Estimated tokens:", estimated_tokens)
print("tokens_text type:", type(tokens_text))
print("has_tokens:", has_tokens)
print("Estimated cost (USD):", round(estimated_cost, 6))

# === AUTO-CHECK (Uses concepts from later modules — do not worry about this code yet!) ===
print()
print("--- Exercise Self-Check ---")
if agent_name == "TODO":
    print("[TODO] Step 1 (agent_name via input())")
elif type(agent_name) is str and agent_name != "":
    print("[PASS] Step 1 (agent_name is non-empty str)")
else:
    print("[FAIL] Step 1 | Got:", repr(agent_name))

if prompt_chars == 0 and raw_chars == "0":
    print("[TODO] Step 2 (prompt_chars via input() and int())")
elif type(prompt_chars) is int and prompt_chars > 0:
    print("[PASS] Step 2 (prompt_chars is int):", prompt_chars)
else:
    print("[FAIL] Step 2 | Expected positive int | Got:", repr(prompt_chars))

if rate_per_1k == 0.0 and raw_rate == "0.0":
    print("[TODO] Step 3 (rate_per_1k via input() and float())")
elif type(rate_per_1k) is float and rate_per_1k > 0.0:
    print("[PASS] Step 3 (rate_per_1k is float):", rate_per_1k)
else:
    print("[FAIL] Step 3 | Expected positive float | Got:", repr(rate_per_1k))

if tokens_text == 0:
    print("[TODO] Step 5 (tokens_text via str())")
elif type(tokens_text) is str:
    print("[PASS] Step 5 (tokens_text is str):", repr(tokens_text))
else:
    print("[FAIL] Step 5 | Expected str | Got:", type(tokens_text))

if has_tokens is None:
    print("[TODO] Step 6 (has_tokens via bool())")
elif type(has_tokens) is bool:
    print("[PASS] Step 6 (has_tokens is bool):", has_tokens)
else:
    print("[FAIL] Step 6 | Expected bool | Got:", type(has_tokens))
