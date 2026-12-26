# Lesson 03 Example: Inspecting Core Data Types in an Agent Config
# Concepts: str, int, float, bool, None, and type().

# Step 1: Define an agent configuration using all 5 core Python data types.
agent_name = "PolicyCopilot"    # str   -> text inside quotes
max_steps = 8                   # int   -> whole number (no decimal point)
temperature = 0.2               # float -> decimal number
strict_mode = True              # bool  -> True or False (capitalized!)
last_error = None               # None  -> "no value yet"

# Step 2: Print each setting alongside its value and Python type.
print("=== AGENT SETTINGS & DATA TYPES ===")
print("agent_name:", agent_name, "| type:", type(agent_name))
print("max_steps:", max_steps, "| type:", type(max_steps))
print("temperature:", temperature, "| type:", type(temperature))
print("strict_mode:", strict_mode, "| type:", type(strict_mode))
print("last_error:", last_error, "| type:", type(last_error))

# Step 3: Compare a number with text that LOOKS like a number!
retries_number = 3
retries_text = "3"
print()
print("retries_number:", retries_number, "| type:", type(retries_number))
print("retries_text:", retries_text, "| type:", type(retries_text))

# Step 4: Simulate recording an error message later in the run.
print()
print("Before failure, last_error is:", last_error, "| type:", type(last_error))
last_error = "Connection timed out"
print("After failure, last_error is:", last_error, "| type:", type(last_error))
