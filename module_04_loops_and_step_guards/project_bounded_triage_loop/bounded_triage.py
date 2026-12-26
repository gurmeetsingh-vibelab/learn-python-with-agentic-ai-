# Project: Interactive Bounded Triage Loop
# Uses ONLY Modules 01-04 concepts (strict zero-forward-reference script).

AGENT_NAME = "BoundedTriageBot"
print(f"=== {AGENT_NAME} (type 'q' or 'quit' to exit) ===")

total_tickets = 0
resolved_count = 0
escalated_count = 0
total_steps_used = 0
session_trace = ""

while True:
    raw_ticket = input("\nTicket description (or 'q' to quit): ")
    ticket = raw_ticket.strip()

    if ticket.lower() == "q" or ticket.lower() == "quit":
        print("Closing triage session...")
        break

    if ticket == "":
        print("[WARN] Blank ticket rejected. Describe the issue.")
        continue

    while True:
        steps_raw = input("Max steps allowed (1-5): ").strip()
        if steps_raw.isdigit():
            max_steps = int(steps_raw)
            if 1 <= max_steps <= 5:
                break
        print("[WARN] Enter a whole number from 1 to 5.")

    lower_ticket = ticket.lower()
    if "503" in lower_ticket or "outage" in lower_ticket or "down" in lower_ticket:
        category = "critical"
        needed_steps = 3
    elif "invoice" in lower_ticket or "refund" in lower_ticket or "billing" in lower_ticket:
        category = "billing"
        needed_steps = 2
    elif "login" in lower_ticket or "password" in lower_ticket or "auth" in lower_ticket:
        category = "auth"
        needed_steps = 2
    else:
        category = "general"
        needed_steps = 1

    total_tickets += 1
    session_trace += f"\n[Ticket #{total_tickets}] ({category}, max_steps={max_steps}) {ticket}\n"
    step = 0

    while step < max_steps:
        step += 1
        total_steps_used += 1
        if step >= needed_steps:
            session_trace += f"  Step {step}/{max_steps}: RESOLVED\n"
            resolved_count += 1
            print(f"[RESOLVED] Ticket #{total_tickets} ({category}) solved on step {step}/{max_steps}.")
            break
        else:
            session_trace += f"  Step {step}/{max_steps}: investigating...\n"
            print(f"  Step {step}/{max_steps}: investigating {category} issue...")
    else:
        escalated_count += 1
        session_trace += f"  -> ESCALATED: exhausted {max_steps} step(s)\n"
        print(f"[ESCALATED] Ticket #{total_tickets} ({category}) hit max_steps={max_steps}.")

print("\n=== Session Trace Report ===")
print(session_trace if session_trace != "" else "No tickets processed.")
print("=== Session Summary ===")
print(f"Total tickets : {total_tickets}")
print(f"Resolved      : {resolved_count}")
print(f"Escalated     : {escalated_count}")
print(f"Total steps   : {total_steps_used}")
