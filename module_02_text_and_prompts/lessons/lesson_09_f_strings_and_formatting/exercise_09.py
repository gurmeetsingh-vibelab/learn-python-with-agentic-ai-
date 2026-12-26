# Exercise 09: F-Strings and Formatting
# Complete each TODO using ONLY concepts from Lessons 01–09 (no indexing/slicing yet).

agent_name = "TriageAI"
raw_topic = "  billing\n"
prompt_tokens = 2400
completion_tokens = 600
cost_usd = 0.00072
latency_seconds = 0.8467

# TODO 1: Build an f-string showing agent_name and total tokens with a comma separator:
#         "TriageAI used 3,000 tokens"
token_summary = ""

# TODO 2: Build an f-string showing latency to 2 decimals and cost to 6 decimals:
#         "Latency: 0.85s | Cost: $0.000720"
telemetry_line = ""

# TODO 3: Build an f-string using !r to inspect raw_topic:
#         "Raw topic: '  billing\\n'"
debug_line = ""

# TODO 4: Build an f-string with literal JSON braces {{ }} containing cleaned topic:
#         '{"topic": "billing", "priority": "high"}'
#         (Hint: call raw_topic.strip() inside the single braces.)
json_line = ""

# TODO 5: Build an aligned row with "Tokens" left-aligned in 10 chars, " | ",
#         and prompt_tokens right-aligned in 10 chars with comma separator:
#         "Tokens     |      2,400"
table_row = ""

print(token_summary)
print(telemetry_line)
print(debug_line)
print(json_line)
print(table_row)

# === AUTO-CHECK (Uses 'if' — taught in Module 03!) ===
print("\n--- AUTO-CHECK RESULTS ---")
if token_summary == "":
    print("[TODO] Task 1: token_summary")
elif token_summary == "TriageAI used 3,000 tokens":
    print("[PASS] Task 1: token_summary")
else:
    print("[FAIL] Task 1: expected -> TriageAI used 3,000 tokens")

if telemetry_line == "":
    print("[TODO] Task 2: telemetry_line")
elif telemetry_line == "Latency: 0.85s | Cost: $0.000720":
    print("[PASS] Task 2: telemetry_line")
else:
    print("[FAIL] Task 2: expected -> Latency: 0.85s | Cost: $0.000720")

if debug_line == "":
    print("[TODO] Task 3: debug_line")
elif debug_line == "Raw topic: '  billing\\n'":
    print("[PASS] Task 3: debug_line")
else:
    print("[FAIL] Task 3: expected -> Raw topic: '  billing\\n'")

if json_line == "":
    print("[TODO] Task 4: json_line")
elif json_line == '{"topic": "billing", "priority": "high"}':
    print("[PASS] Task 4: json_line")
else:
    print('[FAIL] Task 4: expected -> {"topic": "billing", "priority": "high"}')

if table_row == "":
    print("[TODO] Task 5: table_row")
elif table_row == "Tokens     |      2,400":
    print("[PASS] Task 5: table_row")
else:
    print("[FAIL] Task 5: expected -> 'Tokens     |      2,400'")
