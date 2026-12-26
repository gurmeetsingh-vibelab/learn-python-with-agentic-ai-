# Lesson 02 Example: Agent Identity, Model Name, and Step Counter
# Concepts: variables, = (assignment), snake_case, updating values, ALL_CAPS constants.

# Step 1: Constants (values we do NOT plan to change during the run)
AGENT_VERSION = "1.0"
DEFAULT_MODEL = "mini-agent-1"
MAX_STEPS = 5

# Step 2: Variables (values that describe or change during this agent run)
agent_name = "TriageBot"
model_name = DEFAULT_MODEL
current_step = 0
status = "READY"

print("=== AGENT CONFIGURATION ===")
print("Agent name:", agent_name)
print("Version:", AGENT_VERSION)
print("Model:", model_name)
print("Max steps allowed:", MAX_STEPS)
print("Starting step:", current_step)
print("Status:", status)

# Step 3: Simulate the agent advancing through two steps by updating variables.
status = "RUNNING"
current_step = current_step + 1
print()
print("Step updated to:", current_step, "| Status:", status)

current_step = current_step + 1
print("Step updated to:", current_step, "| Status:", status)

# Step 4: Reassign status when the task completes.
status = "DONE"
print("Final step:", current_step, "| Final status:", status)
