# Lesson 09: F-Strings and Formatting
# Agentic AI tie-in: dynamic prompt templates and token/cost telemetry

agent_name = "SupportBot"
model_name = "agent-mini-1"
raw_user = "  maya.lin@acme.io \n"
clean_user = raw_user.strip().lower()
ticket_text = "Payment failed twice with error 503."

prompt_tokens = 1280
completion_tokens = 340
price_per_million_in = 0.15
price_per_million_out = 0.60
latency_seconds = 1.4832

# 1. Basic f-string interpolation and inline math expressions inside { }
cost_usd = (
    (prompt_tokens / 1_000_000) * price_per_million_in
    + (completion_tokens / 1_000_000) * price_per_million_out
)
print(f"Agent {agent_name} ({model_name}) handling ticket from {clean_user}")
print(f"Total tokens: {prompt_tokens + completion_tokens:,}")

# 2. Decimal precision (:.2f, :.6f) and thousands separator (:,)
print(f"Latency: {latency_seconds:.2f}s | Cost: ${cost_usd:.6f}")

# 3. Debug formatting with !r reveals hidden spaces and newline escapes
print(f"Raw user repr: {raw_user!r}")
print(f"Clean user repr: {clean_user!r}")

# 4. Double braces {{ }} output literal JSON curly braces inside an f-string
prompt_template = f"""SYSTEM: You are {agent_name}.
Reply in JSON: {{"sender": "{clean_user}", "status": "triaged"}}
USER: {ticket_text}"""
print("\n--- DYNAMIC PROMPT ---")
print(prompt_template)

# 5. Alignment (<10 left, >10 right) keeps telemetry tables tidy
print("\n--- TELEMETRY ---")
print(f"{'Metric':<10} | {'Value':>10}")
print("-" * 23)
print(f"{'Input':<10} | {prompt_tokens:>10,}")
print(f"{'Output':<10} | {completion_tokens:>10,}")
print(f"{'Latency':<10} | {latency_seconds:>9.2f}s")
print(f"{'Cost':<10} | ${cost_usd:>9.6f}")
