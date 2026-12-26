# Lesson 20 Example: Interactive CLI Loops
# Agentic AI Tie-In: Multi-turn interactive triage agent shell
# Run interactively, or pipe sample input ending with 'q' or 'quit'.

print("=== Triage Shell (type 'q' or 'quit' to exit) ===")

tickets_handled = 0
invalid_inputs = 0

while True:
    raw_ticket = input("\nTicket (or 'q' to quit): ")
    ticket = raw_ticket.strip()

    # 1. Exit command check (case-insensitive)
    if ticket.lower() == "q" or ticket.lower() == "quit":
        print("Exiting triage shell.")
        break

    # 2. Reject blank tickets safely
    if ticket == "":
        invalid_inputs += 1
        print("[WARN] Blank ticket ignored. Please enter a description.")
        continue

    # 3. Validate numeric retry count (1-5) safely using .isdigit() (no try/except needed!)
    while True:
        retries_raw = input("Max retries (1-5): ").strip()
        if retries_raw.isdigit():
            max_retries = int(retries_raw)
            if 1 <= max_retries <= 5:
                break
        invalid_inputs += 1
        print("[WARN] Please enter a whole number from 1 to 5.")

    # 4. Route ticket using Module 03 logic
    lower_ticket = ticket.lower()
    if "503" in lower_ticket or "outage" in lower_ticket:
        category = "critical"
    elif "invoice" in lower_ticket or "refund" in lower_ticket:
        category = "billing"
    else:
        category = "general"

    tickets_handled += 1
    print(f"[ACCEPTED] #{tickets_handled} | category={category} | max_retries={max_retries} | text={ticket!r}")

print(f"\n=== Session Summary: {tickets_handled} ticket(s) handled, {invalid_inputs} invalid input(s) rejected ===")
