# Lesson 06: Strings, Quotes, and Escape Characters
# Agentic AI tie-in: building system and user prompts that contain JSON double quotes

# 1. Single quotes and double quotes both create strings (str)
agent_name = 'HelperBot'
model_name = "agent-mini-1"
print("Agent:", agent_name)
print("Model:", model_name)

# 2. Mixing quotes avoids ugly backslashes
user_quote_a = "I can't sign in to my account."
user_quote_b = 'The error says "Session expired".'
print("User A:", user_quote_a)
print("User B:", user_quote_b)

# 3. Escape characters inside strings: \n, \t, \", \', \\
alert_text = "Alert:\n\tService:\tAuth API\n\tStatus:\t\"503 Unavailable\""
print(alert_text)

escaped_apostrophe = 'Customer note: \'Can\'t reset 2FA\''
print(escaped_apostrophe)

escaped_path = "C:\\agents\\logs\\ticket_01.txt"
print("Escaped path:", escaped_path)

# 4. Raw strings (r"...") keep backslashes literal
raw_log_path = r"C:\agents\logs\ticket_01.txt"
print("Raw path:", raw_log_path)

# 5. Triple-quoted strings ("""...""") hold multi-line prompts cleanly
system_prompt = """You are a calm IT support agent.
Reply ONLY in valid JSON using this exact shape:
{
  "intent": "billing | technical | account",
  "priority": "low | medium | high",
  "reply": "Short helpful response"
}"""

user_prompt = """Customer email:
"I'm locked out after seeing 'Error 401' twice."
Please classify this ticket."""

print("--- SYSTEM PROMPT ---")
print(system_prompt)
print("--- USER PROMPT ---")
print(user_prompt)
