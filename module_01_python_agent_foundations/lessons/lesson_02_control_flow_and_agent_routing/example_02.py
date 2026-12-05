"""Lesson 02 Example: Python Control Flow -> Deterministic Intent Routing & Loop Guard.

WHAT WE ARE BUILDING:
1. Part A demonstrates basic `if / elif / else` branching and a `for` loop with `range()` + `break`.
2. Part B builds a realistic deterministic Intent Router + Confidence Gate + Bounded Agent Loop:
   - Classifies an incoming support ticket into `incident_response`, `billing_ops`, or `general_support`.
   - Stops early (`return`) if confidence is below `0.75`.
   - Runs a bounded diagnostic `while` loop (`max_steps = 4`) using `continue` and `break`.

Run this file:
    python module_01_python_agent_foundations/lessons/lesson_02_control_flow_and_agent_routing/example_02.py
"""


def main() -> None:
    # ------------------------------------------------------------------
    # PART A: Simple Python Basics (if/elif/else and for-loop + break)
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE CONTROL FLOW BASICS ===")
    battery_percent = 18

    # Python checks `if` -> `elif` -> `else` from top to bottom and runs ONLY the first True branch.
    # Every header ends with `:` and its body is indented by 4 spaces.
    if battery_percent >= 50:
        battery_status = "good"
    elif battery_percent >= 20:
        battery_status = "low"
    else:
        battery_status = "critical"
    print(f"Battery {battery_percent}% -> status={battery_status}")

    # `range(1, 6)` generates integers 1, 2, 3, 4, 5 (the stop number 6 is NOT included).
    for num in range(1, 6):
        if num == 3:
            print("Found 3, breaking out of loop early!")
            break  # `break` exits the `for` loop immediately; 4 and 5 never run.
        print(f"Checking number: {num}")
    print()  # `print()` with no arguments prints a blank line for readability.

    # ------------------------------------------------------------------
    # PART B: Agentic Intent Router, Confidence Gate & Bounded Loop
    # ------------------------------------------------------------------
    print("=== PART B: AGENTIC ROUTING & LOOP GUARD ===")
    ticket = "Urgent: production API returning 503 outage for all users"
    # Normalize text to lowercase so `"OUTAGE"`, `"Outage"`, and `"outage"` all match `"outage"`.
    lower_ticket = ticket.lower()

    # 1. Deterministic keyword + severity router:
    #    IMPORTANT: Repeat `in lower_ticket` on EVERY side of `or`!
    #    Writing `"outage" or "503" in lower_ticket` would always be True because `"outage"` is truthy.
    if "outage" in lower_ticket or "503" in lower_ticket or "down" in lower_ticket:
        route = "incident_response"
        confidence = 0.94
    elif "refund" in lower_ticket or "invoice" in lower_ticket:
        route = "billing_ops"
        confidence = 0.88
    else:
        route = "general_support"
        confidence = 0.60

    # `:.2f` formats `confidence` to 2 decimal places (e.g. `0.94`).
    print(f"Ticket routed to: {route} (confidence={confidence:.2f})")

    # 2. Confidence gate (early `return`):
    #    If confidence is too low, exit `main()` immediately instead of guessing autonomously.
    if confidence < 0.75:
        print("Confidence too low -> escalating directly to human triage.")
        return

    # 3. Simulated bounded agent step loop:
    #    `max_steps` prevents runaway loops if an issue never resolves.
    max_steps = 4
    step = 0
    resolved = False

    while step < max_steps:
        # `+=` means `step = step + 1`. Always increment BEFORE any `continue` statement,
        # otherwise `continue` jumps back to `while` with `step` stuck forever!
        step += 1
        print(f"[Step {step}/{max_steps}] Executing diagnostic check for {route}...")

        if step == 1:
            print("  -> Observation: Health endpoint returned 503.")
            continue  # Skips remaining lines in this iteration and jumps back to `while step < max_steps:`
        if step == 2:
            print("  -> Observation: Restarted edge worker; health endpoint now 200 OK.")
            resolved = True
            break     # Goal achieved -> exits the `while` loop immediately (steps 3 and 4 don't run).

    # `if resolved:` checks the boolean directly (cleaner than `if resolved == True:`).
    if resolved:
        print(f"Result: Incident resolved in {step} steps.")
    else:
        print("Result: Max steps reached without resolution -> paging on-call engineer.")


if __name__ == "__main__":
    main()
