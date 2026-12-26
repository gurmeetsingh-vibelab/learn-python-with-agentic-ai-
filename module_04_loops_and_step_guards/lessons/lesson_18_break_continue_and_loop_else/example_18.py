# Lesson 18 Example: break, continue & Loop else
# Agentic AI Tie-In: Stop on resolution, skip noisy turns, escalate on exhaustion

MAX_STEPS = 5

# Simulated incoming agent turns (stored separately because lists are Module 05)
turn_1 = "   "
turn_2 = "[NOISE] heartbeat ok"
turn_3 = "ERROR 503 confirmed on checkout"
turn_4 = "RESOLVED: pod restarted and healthy"
turn_5 = "post-close status chime"

print("=== Part A: Incident Loop (stops early with break) ===")
step = 0
useful_turns = 0

while step < MAX_STEPS:
    # CRITICAL RULE: increment step BEFORE any 'continue' so you never loop forever!
    step += 1

    if step == 1:
        current = turn_1
    elif step == 2:
        current = turn_2
    elif step == 3:
        current = turn_3
    elif step == 4:
        current = turn_4
    else:
        current = turn_5

    if current.strip() == "" or current.startswith("[NOISE]"):
        print(f"Step {step}/{MAX_STEPS}: skipped noisy/empty turn")
        continue

    useful_turns += 1
    print(f"Step {step}/{MAX_STEPS}: processing -> {current}")

    if "RESOLVED" in current:
        print(f"Incident resolved on step {step}. Stopping immediately!")
        break
else:
    # Runs ONLY if the while loop finished normally without hitting 'break'
    print("ESCALATE: max_steps exhausted without resolution!")

print(f"Useful turns processed: {useful_turns}")

print("\n=== Part B: for ... else (no break -> else runs) ===")
log_text = "503 timeout retry still failing"
for char in log_text:
    if char == "!":
        print("Found urgent '!' marker.")
        break
else:
    print("No '!' marker found — escalate to manual review.")
