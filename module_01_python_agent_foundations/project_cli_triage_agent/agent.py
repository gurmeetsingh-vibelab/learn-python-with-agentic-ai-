"""Module 01 Project: CLI Support Ticket Triage Agent."""


def build_triage_prompt(customer_email: str, ticket_text: str, max_steps: int) -> str:
    """Format a structured triage prompt from customer details."""
    clean_email = customer_email.strip().lower()
    clean_ticket = ticket_text.strip()
    return (
        f"Role: SupportTriageAgent\n"
        f"MaxSteps: {max_steps}\n"
        f"Customer: {clean_email}\n"
        f"Ticket: {clean_ticket}"
    )


def tool_lookup_account(email: str) -> str:
    """Look up customer subscription tier."""
    accounts = {
        "cto@globex.com": "tier=enterprise, sla=15m",
        "dev@indie.io": "tier=pro, sla=4h",
    }
    return accounts.get(email.strip().lower(), "tier=free, sla=48h")


def tool_check_service_status(service_name: str) -> str:
    """Inspect current operational health of a platform service."""
    health = {
        "checkout-api": "status=degraded, error_rate=18%",
        "auth-api": "status=healthy, error_rate=0%",
    }
    return health.get(service_name, "status=healthy, error_rate=0%")


def tool_lookup_billing(email: str) -> str:
    """Check recent billing anomalies for a customer email."""
    if email.strip().lower() == "dev@indie.io":
        return "duplicate_charge=True, amount_usd=49.00"
    return "duplicate_charge=False, amount_usd=0.00"


def classify_intent(ticket_text: str) -> str:
    """Determine primary ticket intent using deterministic keyword rules."""
    text = ticket_text.lower()
    if "503" in text or "outage" in text or "down" in text or "checkout" in text:
        return "outage"
    if "refund" in text or "double charge" in text or "invoice" in text:
        return "billing"
    return "general"


def triage_ticket(customer_email: str, ticket_text: str, max_steps: int = 4) -> dict[str, object]:
    """Run a bounded Think-Act-Observe triage loop and return a structured report."""
    prompt = build_triage_prompt(customer_email, ticket_text, max_steps)
    intent = classify_intent(ticket_text)
    observations: list[str] = []
    steps_taken = 0

    while steps_taken < max_steps:
        steps_taken += 1

        if steps_taken == 1:
            account_info = tool_lookup_account(customer_email)
            observations.append(f"lookup_account -> {account_info}")
            continue

        if steps_taken == 2 and intent == "outage":
            service_name = "checkout-api" if "checkout" in ticket_text.lower() else "auth-api"
            status_info = tool_check_service_status(service_name)
            observations.append(f"check_service_status({service_name}) -> {status_info}")
            break

        if steps_taken == 2 and intent == "billing":
            billing_info = tool_lookup_billing(customer_email)
            observations.append(f"lookup_billing -> {billing_info}")
            break

        observations.append("general_faq_lookup -> matched standard documentation")
        break

    joined_obs = " | ".join(observations)
    is_enterprise = "tier=enterprise" in joined_obs
    is_degraded = "status=degraded" in joined_obs
    has_duplicate = "duplicate_charge=True" in joined_obs

    if is_degraded and is_enterprise:
        severity = "P1"
        decision = "escalate_oncall"
    elif has_duplicate:
        severity = "P2"
        decision = "escalate_billing_approval"
    else:
        severity = "P3"
        decision = "auto_resolve"

    return {
        "prompt": prompt,
        "intent": intent,
        "severity": severity,
        "decision": decision,
        "steps_taken": steps_taken,
        "observations": observations,
    }


def main() -> None:
    sample_tickets = [
        ("cto@globex.com", "Urgent! Our checkout flow is returning 503 outage errors."),
        ("dev@indie.io", "Hi, I see a double charge on my latest invoice."),
        ("user@example.com", "How can I change my workspace timezone?"),
    ]

    for email, text in sample_tickets:
        result = triage_ticket(email, text)
        print("=" * 60)
        print(f"Customer: {email} | Intent: {result['intent']}")
        print(f"Severity: {result['severity']} | Decision: {result['decision']} | Steps: {result['steps_taken']}")
        for obs in result["observations"]:  # type: ignore[attr-defined]
            print(f"  - {obs}")


if __name__ == "__main__":
    main()
