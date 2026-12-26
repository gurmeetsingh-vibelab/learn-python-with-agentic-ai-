# Lesson 01 Example: Agent Startup Banner & Log Lines
# Python reads and runs this file one line at a time, from top to bottom.

# Step 1: Print a clean startup banner so operators can spot a new run.
print("========================================")
print("   SUPPORT TRIAGE AGENT - STARTING UP")
print("========================================")

# An empty print() writes a blank line to give the output breathing room.
print()

# Step 2: Print step-by-step startup log lines.
print("[BOOT] Loading configuration...")
print("[BOOT] Model selected: mini-agent-1")
print("[BOOT] Safety checks: enabled")

# Step 3: Print a message with multiple pieces separated by commas.
print("[INFO] Ready to handle ticket:", "#1042")

# Step 4: Leave a blank line, then announce completion.
print()
print("Status:", "ONLINE")
print("========================================")
