"""Lesson 02 Example: Python Control Flow -> Deterministic Intent Routing & Loop Guard.

Run this file:
    python module_01_python_agent_foundations/lessons/lesson_02_control_flow_and_agent_routing/example_02.py
"""


def main() -> None:
    # ------------------------------------------------------------------
    # PART A: Simple Python Basics (if/elif/else and for-loop + break)
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE CONTROL FLOW BASICS ===")
    battery_percent = 18
    if battery_percent >= 50:
        battery_status = "good"
    elif battery_percent >= 20:
        battery_status = "low"
    else:
        battery_status = "critical"
    print(f"Battery {battery_percent}% -> status={battery_status}")

    # Simple for-loop scanning numbers until we find our target
    for num in range(1, 6):
        if num == 3:
            print("Found 3, breaking out of loop early!")
            break
        print(f"Checking number: {num}")
    print()

    # ------------------------------------------------------------------
    # PART B: Agentic Intent Router, Confidence Gate & Bounded Loop
    # ------------------------------------------------------------------
    print("=== PART B: AGENTIC ROUTING & LOOP GUARD ===")
    ticket = "Urgent: production API returning 503 outage for all users"
    lower_ticket = ticket.lower()  # Normalize case so "OUTAGE" matches "outage"

    # 1. Deterministic keyword + severity router
    if "outage" in lower_ticket or "503" in lower_ticket or "down" in lower_ticket:
        route = "incident_response"
        confidence = 0.94
    elif "refund" in lower_ticket or "invoice" in lower_ticket:
        route = "billing_ops"
        confidence = 0.88
    else:
        route = "general_support"
        confidence = 0.60

    print(f"Ticket routed to: {route} (confidence={confidence:.2f})")

    # 2. Confidence gate before autonomous execution
    if confidence < 0.75:
        print("Confidence too low -> escalating directly to human triage.")
        return

    # 3. Simulated bounded agent step loop (max_steps prevents infinite loops)
    max_steps = 4
    step = 0
    resolved = False

    while step < max_steps:
        step += 1
        print(f"[Step {step}/{max_steps}] Executing diagnostic check for {route}...")

        if step == 1:
            print("  -> Observation: Health endpoint returned 503.")
            continue  # Skip remaining lines in this iteration and move to Step 2
        if step == 2:
            print("  -> Observation: Restarted edge worker; health endpoint now 200 OK.")
            resolved = True
            break     # Goal achieved -> exit the loop immediately

    if resolved:
        print(f"Result: Incident resolved in {step} steps.")
    else:
        print("Result: Max steps reached without resolution -> paging on-call engineer.")


if __name__ == "__main__":
    main()
