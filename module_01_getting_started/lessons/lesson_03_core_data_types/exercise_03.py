# Lesson 03 Exercise: Build a Typed Agent Profile
# Goal: Practice str, int, float, bool, None, and type().
#
# Run this file with:
#   python3 module_01_getting_started/lessons/lesson_03_core_data_types/exercise_03.py

# Step 1: Set agent_role to a str (text) with value "Research Assistant".
# TODO: Replace None with "Research Assistant".
agent_role = None

# Step 2: Set max_steps to an int (whole number) with value 6.
# TODO: Replace None with 6.
max_steps = None

# Step 3: Set temperature to a float (decimal number) with value 0.5.
# TODO: Replace None with 0.5.
temperature = None

# Step 4: Set allow_tools to a bool (True or False) with value True.
# TODO: Replace None with True.
allow_tools = None

# Step 5: Set last_error to None (meaning no error has happened yet).
# Notice this one is ALREADY None — leave it as None!
last_error = None

# Print each value and inspect its type with type().
print("agent_role:", agent_role, "| type:", type(agent_role))
print("max_steps:", max_steps, "| type:", type(max_steps))
print("temperature:", temperature, "| type:", type(temperature))
print("allow_tools:", allow_tools, "| type:", type(allow_tools))
print("last_error:", last_error, "| type:", type(last_error))

# === AUTO-CHECK (Uses concepts from later modules — do not worry about this code yet!) ===
print()
print("--- Exercise Self-Check ---")
checks = [
    ("Step 1 (agent_role is str)", agent_role, "Research Assistant", str, True),
    ("Step 2 (max_steps is int)", max_steps, 6, int, True),
    ("Step 3 (temperature is float)", temperature, 0.5, float, True),
    ("Step 4 (allow_tools is bool)", allow_tools, True, bool, True),
    ("Step 5 (last_error is None)", last_error, None, type(None), False),
]
for label, actual, expected, expected_type, is_todo_none in checks:
    if is_todo_none and actual is None:
        print("[TODO]", label)
    elif type(actual) is expected_type and actual == expected:
        print("[PASS]", label)
    else:
        print("[FAIL]", label, "| Expected:", expected, expected_type, "| Got:", actual, type(actual))
