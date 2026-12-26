# Lesson 16 Example: for Loops & range()
# Agentic AI Tie-In: Numbering reasoning steps & scanning prompt characters

AGENT_NAME = "StepPlanner"
TOTAL_STEPS = 4
prompt = "URGENT: Server 503 outage! Ticket #402"

print(f"=== {AGENT_NAME}: Planned Reasoning Run ===")

# 1. range(start, stop) stops BEFORE 'stop', so use TOTAL_STEPS + 1
for step in range(1, TOTAL_STEPS + 1):
    if step == 1:
        action = "Read incoming ticket"
    elif step == 2:
        action = "Classify severity"
    elif step == 3:
        action = "Select safe action"
    else:
        action = "Write summary"
    print(f"Step {step}/{TOTAL_STEPS}: {action}")

# 2. range(start, stop, step) generates retry delays: 2, 4, 6, 8 seconds
print("\nRetry delay schedule (seconds):")
for delay in range(2, 9, 2):
    print(f"  - wait {delay}s")

# 3. Looping over characters in a string to scan a prompt
digit_count = 0
space_count = 0
alert_count = 0

for char in prompt:
    if char in "0123456789":
        digit_count = digit_count + 1
    elif char == " ":
        space_count = space_count + 1
    elif char in "!#":
        alert_count = alert_count + 1

print(f"\nPrompt scan: {prompt!r}")
print(f"Length: {len(prompt)} chars | Digits: {digit_count} | Spaces: {space_count} | Alerts (!/#): {alert_count}")
