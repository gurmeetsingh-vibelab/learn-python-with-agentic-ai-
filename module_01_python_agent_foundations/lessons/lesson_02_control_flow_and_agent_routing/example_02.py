"""Lesson 02 Example: Control Flow & Routing -> Support Ticket Intent Router & Loop Guard.

THE BIG PICTURE:
This is Step 2 of 3 in building the **CLI Support Ticket Triage Agent**
(`module_01_python_agent_foundations/project_cli_triage_agent/`):
- Step 1 (Lesson 01): Clean raw customer emails/tickets and build structured prompts.
- Step 2 (Lesson 02 - HERE): Classify intent (`outage`, `billing`, `general`) & guard step loops.
- Step 3 (Lesson 03): Package diagnostic checks as modular tools inside a ReAct loop.

THE PROBLEM WE ARE SOLVING:
An autonomous agent without routing or loop limits can misclassify tickets or loop forever
burning API budget. We need deterministic `if / elif / else` routing, a confidence gate,
and a `while steps < max_steps` safety bound.

1. Part A shows `if / elif / else` SLA priority checks and a `for` loop with `range()` + `break`
   on a support-ticket diagnostic retry sequence.
2. Part B builds the Triage Agent's Intent Router (`outage`, `billing`, `general`), Confidence
   Gate (`< 0.75`), and Bounded Diagnostic Loop (`max_steps = 4`) with `continue` and `break`.

Run this file:
    python module_01_python_agent_foundations/lessons/lesson_02_control_flow_and_agent_routing/example_02.py
"""

import sys


def triage_ticket_demo(ticket: str, max_steps: int = 4) -> None:
    """Route a support ticket deterministically and run a bounded diagnostic loop."""
    # Normalize text to lowercase so `"OUTAGE"`, `"Outage"`, and `"outage"` all match `"outage"`.
    lower_ticket = ticket.lower()

    # 1. Deterministic keyword + intent router:
    #    IMPORTANT: Repeat `in lower_ticket` on EVERY side of `or`!
    #    Writing `"outage" or "503" in lower_ticket` would always be True because `"outage"` is truthy.
    if "outage" in lower_ticket or "503" in lower_ticket or "down" in lower_ticket:
        intent = "outage"
        confidence = 0.94
    elif "refund" in lower_ticket or "invoice" in lower_ticket or "charge" in lower_ticket:
        intent = "billing"
        confidence = 0.88
    else:
        intent = "general"
        confidence = 0.60

    # `:.2f` formats `confidence` to 2 decimal places (e.g. `0.94`).
    print(f"Ticket routed to: intent={intent} (confidence={confidence:.2f})")

    # 2. Confidence gate (early `return`):
    #    If confidence is too low, exit immediately instead of guessing autonomously.
    if confidence < 0.75:
        print("Confidence < 0.75 -> escalating directly to human / auto_resolve FAQ.")
        return

    # 3. Simulated bounded agent step loop:
    #    `max_steps` prevents runaway loops if an issue never resolves.
    step = 0
    resolved = False

    while step < max_steps:
        # `+=` means `step = step + 1`. Always increment BEFORE any `continue` statement,
        # otherwise `continue` jumps back to `while` with `step` stuck forever!
        step += 1
        print(f"[Step {step}/{max_steps}] Executing diagnostic check for intent={intent}...")

        if step == 1:
            print("  -> Observation: Checked customer account tier (enterprise, sla=15m).")
            continue  # Skips remaining lines in this iteration and jumps back to `while step < max_steps:`
        if step == 2:
            print("  -> Observation: Confirmed root cause & prepared triage decision.")
            resolved = True
            break     # Goal achieved -> exits the `while` loop immediately (steps 3 and 4 don't run).

    # `if resolved:` checks the boolean directly (cleaner than `if resolved == True:`).
    if resolved:
        print(f"Result: Triage completed in {step} steps.")
    else:
        print("Result: Max steps reached -> paging on-call engineer.")


def interactive_sandbox() -> None:
    """Let the learner test intent routing & loop guards with custom support tickets."""
    print("\n=== INTERACTIVE SANDBOX (Lesson 02) ===")
    print("Enter a support ticket to watch routing + bounded loop (Enter for default, 'q' to quit).")
    while True:
        try:
            ticket = input("\nTicket text [default: 'Double charge on my monthly invoice']: ")
            if ticket.strip().lower() == "q":
                print("Exiting sandbox.")
                break
            if not ticket.strip():
                ticket = "Double charge on my monthly invoice"
        except (EOFError, KeyboardInterrupt):
            print("\nExiting sandbox.")
            break
        triage_ticket_demo(ticket)


def main() -> None:
    # ------------------------------------------------------------------
    # PART A: Control Flow Basics in the Support-Triage Domain
    # ------------------------------------------------------------------
    print("=== PART A: SUPPORT SLA & RETRY LOOP BASICS ===")
    sla_minutes_left = 10

    # Python checks `if` -> `elif` -> `else` from top to bottom and runs ONLY the first True branch.
    # Every header ends with `:` and its body is indented by 4 spaces.
    if sla_minutes_left >= 60:
        sla_status = "ok"
    elif sla_minutes_left >= 15:
        sla_status = "warning"
    else:
        sla_status = "critical"
    print(f"SLA remaining {sla_minutes_left}m -> status={sla_status}")

    # `range(1, 5)` generates integers 1, 2, 3, 4 (the stop number 5 is NOT included).
    for attempt in range(1, 5):
        if attempt == 2:
            print("Attempt 2 detected 503 error, stopping retry probe early!")
            break  # `break` exits the `for` loop immediately; attempts 3 and 4 never run.
        print(f"Probing checkout-api health (attempt {attempt})...")
    print()  # `print()` with no arguments prints a blank line for readability.

    # ------------------------------------------------------------------
    # PART B: Triage Intent Router, Confidence Gate & Bounded Loop
    # ------------------------------------------------------------------
    print("=== PART B: AGENTIC ROUTING & LOOP GUARD ===")
    triage_ticket_demo("Urgent: production checkout-api returning 503 outage for all users")

    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_sandbox()


if __name__ == "__main__":
    main()
