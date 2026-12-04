"""Lesson 02 Example: Python Control Flow -> Deterministic Intent Routing & Loop Guard.

What this script demonstrates:
- Part A: `if / elif / else` branching, `range(start, stop)`, `for` loops, and `break`.
- Part B: `.lower()` + `in` keyword routing, early `return` confidence gate, and a
          bounded `while` loop using `+=`, `continue`, and `break`.

Run this file:
    python module_01_python_agent_foundations/lessons/lesson_02_control_flow_and_agent_routing/example_02.py
"""


def main() -> None:
    """`-> None` means main() prints output and returns nothing."""
    # ------------------------------------------------------------------
    # PART A: Simple Python Basics (if/elif/else and for-loop + break)
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE CONTROL FLOW BASICS ===")
    battery_percent = 18
    # Python checks top-to-bottom and runs ONLY the first True branch:
    if battery_percent >= 50:
        battery_status = "good"
    elif battery_percent >= 20:
        battery_status = "low"
    else:
        battery_status = "critical"
    print(f"Battery {battery_percent}% -> status={battery_status}")

    # `range(1, 6)` produces 1, 2, 3, 4, 5 (the stop number 6 is excluded)
    for num in range(1, 6):
        if num == 3:
            print("Found 3, breaking out of loop early!")
            break  # Stops the `for` loop immediately; 4 and 5 are skipped
        print(f"Checking number: {num}")
    print()  # `print()` with no arguments prints a blank line

    # ------------------------------------------------------------------
    # PART B: Agentic Intent Router, Confidence Gate & Bounded Loop
    # ------------------------------------------------------------------
    print("=== PART B: AGENTIC ROUTING & LOOP GUARD ===")
    ticket = "Urgent: production API returning 503 outage for all users"
    lower_ticket = ticket.lower()  # Normalize case so "OUTAGE" matches "outage"

    # 1. Deterministic keyword + severity router (`in` must be repeated on each `or` side!)
    if "outage" in lower_ticket or "503" in lower_ticket or "down" in lower_ticket:
        route = "incident_response"
        confidence = 0.94
    elif "refund" in lower_ticket or "invoice" in lower_ticket:
        route = "billing_ops"
        confidence = 0.88
    else:
        route = "general_support"
        confidence = 0.60

    # `:.2f` formats the float to 2 decimal places
    print(f"Ticket routed to: {route} (confidence={confidence:.2f})")

    # 2. Confidence gate before autonomous execution (`return` exits main() immediately)
    if confidence < 0.75:
        print("Confidence too low -> escalating directly to human triage.")
        return

    # 3. Simulated bounded agent step loop (`max_steps` prevents infinite loops)
    max_steps = 4
    step = 0
    resolved = False

    while step < max_steps:
        step += 1  # Increment BEFORE `continue` so we never get stuck in an infinite loop!
        print(f"[Step {step}/{max_steps}] Executing diagnostic check for {route}...")

        if step == 1:
            print("  -> Observation: Health endpoint returned 503.")
            continue  # Skip lines below in this turn and jump back to `while step < max_steps:`
        if step == 2:
            print("  -> Observation: Restarted edge worker; health endpoint now 200 OK.")
            resolved = True
            break     # Goal achieved -> exit the `while` loop immediately

    # `if resolved:` checks the bool directly (same as `if resolved == True:`)
    if resolved:
        print(f"Result: Incident resolved in {step} steps.")
    else:
        print("Result: Max steps reached without resolution -> paging on-call engineer.")


# Only execute main() when run directly (`python example_02.py`).
if __name__ == "__main__":
    main()
