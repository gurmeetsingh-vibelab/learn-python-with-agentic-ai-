# Solution 09: F-Strings and Formatting
# Uses ONLY concepts from Lessons 01–09 (zero forward references).

agent_name = "TriageAI"
raw_topic = "  billing\n"
prompt_tokens = 2400
completion_tokens = 600
cost_usd = 0.00072
latency_seconds = 0.8467

# Task 1: Inline addition + thousands separator inside { }
token_summary = f"{agent_name} used {prompt_tokens + completion_tokens:,} tokens"

# Task 2: Fixed decimal formatting with :.2f and :.6f
telemetry_line = f"Latency: {latency_seconds:.2f}s | Cost: ${cost_usd:.6f}"

# Task 3: !r displays quotes and escape characters like \n
debug_line = f"Raw topic: {raw_topic!r}"

# Task 4: {{ and }} produce literal JSON curly braces
json_line = f'{{"topic": "{raw_topic.strip()}", "priority": "high"}}'

# Task 5: Left alignment (<10) and right alignment (>10) with comma separator
table_row = f"{'Tokens':<10} | {prompt_tokens:>10,}"

print(token_summary)
print(telemetry_line)
print(debug_line)
print(json_line)
print(table_row)
