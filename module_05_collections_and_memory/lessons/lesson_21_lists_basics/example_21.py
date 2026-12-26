# Lesson 21 Example: Lists Basics
# Agentic AI Tie-In: Storing agent observations & conversation messages

AGENT_NAME = "MemoryBuffer"
print(f"=== {AGENT_NAME}: Observation & Message Log ===")

# 1. Creating a list and checking if it is empty
observations = []
if not observations:
    print("Observation buffer is empty. Starting fresh run.")

# 2. Adding items with .append() (adds to the end)
observations.append("Ticket received: 503 outage")
observations.append("Health check: api-gateway timeout")
observations.append("Retry scheduled")

# 3. Adding multiple items at once with .extend()
extra_notes = ["Cache hit rate dropped", "Escalation rule matched"]
observations.extend(extra_notes)

# 4. Reading by index and updating an item in place
print(f"\nFirst observation: {observations[0]}")
print(f"Latest observation: {observations[-1]}")
observations[2] = "Retry succeeded (200 OK)"

# 5. Inserting at a specific position with .insert()
observations.insert(0, "[SYSTEM] Triage agent initialized")

# 6. Removing by value (.remove) and removing by position (.pop)
observations.remove("Cache hit rate dropped")
removed_last = observations.pop()
print(f"Popped note: {removed_last!r}")

# 7. Final buffer state
print(f"\nActive observations ({len(observations)} items):")
for item in observations:
    print(f"  - {item}")
