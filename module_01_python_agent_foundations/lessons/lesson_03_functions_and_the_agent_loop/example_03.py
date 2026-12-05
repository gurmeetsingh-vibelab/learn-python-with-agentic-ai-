"""Lesson 03 Example: Functions & Tools -> Modular Support Triage ReAct Loop.

THE BIG PICTURE:
This is Step 3 of 3 in building the **CLI Support Ticket Triage Agent**
(`module_01_python_agent_foundations/project_cli_triage_agent/`):
- Step 1 (Lesson 01): Clean raw customer emails/tickets and build structured prompts.
- Step 2 (Lesson 02): Classify intent (`outage`, `billing`, `general`) & guard step loops.
- Step 3 (Lesson 03 - HERE): Package diagnostic checks as modular tools inside a ReAct loop.

THE PROBLEM WE ARE SOLVING:
Putting all diagnostic logic in one giant `if/else` script makes agents impossible to
test or extend. Instead, we wrap each capability in a single-purpose function ("tool")
that returns an observation string, and drive them with a Think -> Act -> Observe loop.

1. Part A shows how Python functions (`def`) accept required & default parameters and
   hand values back with `return` using a support-SLA helper.
2. Part B builds a modular ReAct agent using `tool_lookup_account`,
   `tool_check_service_status`, and `tool_lookup_billing` to triage a live ticket.

Run this file:
    python module_01_python_agent_foundations/lessons/lesson_03_functions_and_the_agent_loop/example_03.py
"""

import sys


# ------------------------------------------------------------------
# PART A: Simple Function Basics in the Support-Triage Domain
# ------------------------------------------------------------------
def format_sla_badge(tier: str, sla_minutes: int = 240) -> str:
    """Return a formatted SLA badge string (`sla_minutes` defaults to 240 if omitted).

    Syntax notes:
    - `tier: str` is required; `sla_minutes: int = 240` is optional (has `= 240`).
    - `return` sends the computed `str` back to the caller (unlike `print()`, which returns None).
    """
    return f"[{tier.upper()} | SLA={sla_minutes}m]"


# ------------------------------------------------------------------
# PART B: Functions as Triage Agent Tools & The ReAct Loop
# ------------------------------------------------------------------
def tool_lookup_account(email: str) -> str:
    """Look up subscription tier and SLA for a customer email.

    In agent frameworks (Gemini, OpenAI, FastMCP), this docstring and parameter type
    (`email: str`) tell the LLM when and how to invoke the tool.
    """
    accounts = {
        "cto@globex.com": "tier=enterprise, sla=15m",
        "dev@indie.io": "tier=pro, sla=4h",
    }
    # `.get(key, fallback)` safely returns the fallback string if `email` is missing.
    return accounts.get(email.strip().lower(), "tier=free, sla=48h")


def tool_check_service_status(service_name: str) -> str:
    """Check operational health for a named microservice (`checkout-api` or `auth-api`)."""
    statuses = {
        "checkout-api": "status=degraded, error_rate=18%",
        "auth-api": "status=healthy, error_rate=0%",
    }
    return statuses.get(service_name, f"unknown service '{service_name}'")


def tool_lookup_billing(email: str) -> str:
    """Check whether a customer account has a recent duplicate billing charge."""
    if email.strip().lower() == "dev@indie.io":
        return "duplicate_charge=True, amount_usd=49.00"
    return "duplicate_charge=False, amount_usd=0.00"


def reason_next_step(email: str, ticket: str, observations: list[str]) -> tuple[str, str]:
    """Simulated LLM 'Think' step returning a 2-item tuple `(action_type, argument)`.

    `-> tuple[str, str]` packs two strings inside `(a, b)` so the caller can unpack
    them in one line: `action, arg = reason_next_step(...)`.
    """
    if len(observations) == 0:
        return ("lookup_account", email)
    lower = ticket.lower()
    if len(observations) == 1:
        if "outage" in lower or "503" in lower:
            return ("check_service_status", "checkout-api")
        if "billing" in lower or "charge" in lower or "invoice" in lower:
            return ("lookup_billing", email)
    # `" | ".join(list)` glues every string in `observations` together with `" | "` between them.
    summary = " | ".join(observations)
    return ("final_answer", f"Triage complete: {summary}")


def execute_tool(tool_name: str, arg: str) -> str:
    """'Act' step: dispatch `tool_name` to the matching helper function and return its text."""
    if tool_name == "lookup_account":
        return tool_lookup_account(arg)
    if tool_name == "check_service_status":
        return tool_check_service_status(arg)
    if tool_name == "lookup_billing":
        return tool_lookup_billing(arg)
    return f"ERROR: Unknown tool '{tool_name}'"


def run_agent(email: str, ticket: str, max_steps: int = 4) -> str:
    """Run the Think -> Act -> Observe loop until a final answer or `max_steps`."""
    observations: list[str] = []  # Accumulates tool results step by step

    # `range(1, max_steps + 1)` includes `max_steps` (`1, 2, 3, 4`).
    for step in range(1, max_steps + 1):
        # 1. THINK: Tuple unpacking splits `(action_type, argument)` into 2 variables.
        action, arg = reason_next_step(email, ticket, observations)
        print(f"[Step {step}] Think -> action={action}, arg={arg}")

        if action == "final_answer":
            return arg  # Exits `run_agent()` immediately with the completed summary

        # 2. ACT & 3. OBSERVE: Call the chosen tool and `.append()` its result.
        observation = execute_tool(action, arg)
        print(f"[Step {step}] Observe -> {observation}")
        observations.append(observation)

    return "Stopped: max_steps reached without a final answer."


def interactive_sandbox() -> None:
    """Let the learner run the modular ReAct loop on custom customer tickets."""
    print("\n=== INTERACTIVE SANDBOX (Lesson 03) ===")
    print("Test the ReAct loop (try cto@globex.com or dev@indie.io; Enter for default, 'q' to quit).")
    while True:
        try:
            email = input("\nCustomer email [default: 'dev@indie.io']: ")
            if email.strip().lower() == "q":
                print("Exiting sandbox.")
                break
            if not email.strip():
                email = "dev@indie.io"

            ticket = input("Ticket text [default: 'Double charge on my billing invoice']: ")
            if ticket.strip().lower() == "q":
                print("Exiting sandbox.")
                break
            if not ticket.strip():
                ticket = "Double charge on my billing invoice"
        except (EOFError, KeyboardInterrupt):
            print("\nExiting sandbox.")
            break
        print(f"\nResult -> {run_agent(email, ticket)}")


def main() -> None:
    print("=== PART A: SIMPLE TRIAGE FUNCTION DEMO ===")
    print(f"Default SLA badge -> {format_sla_badge('pro')}")
    # Passing `sla_minutes=15` by name is a keyword argument overriding the default `240`.
    print(f"Custom SLA badge  -> {format_sla_badge('enterprise', sla_minutes=15)}\n")

    print("=== PART B: MODULAR REACT AGENT LOOP ===")
    answer = run_agent("cto@globex.com", "Urgent: checkout-api 503 outage!")
    print("\nFINAL AGENT RESPONSE:")
    print(answer)

    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_sandbox()


if __name__ == "__main__":
    main()
