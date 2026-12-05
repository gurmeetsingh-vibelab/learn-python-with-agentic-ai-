"""Lesson 01 Example: Variables, Strings & Prompts -> Support Ticket Triage.

THE BIG PICTURE:
This is Step 1 of 3 in building the **CLI Support Ticket Triage Agent**
(`module_01_python_agent_foundations/project_cli_triage_agent/`):
- Step 1 (Lesson 01 - HERE): Clean raw customer emails/tickets and build structured prompts.
- Step 2 (Lesson 02): Classify intent (`outage`, `billing`, `general`) & guard step loops.
- Step 3 (Lesson 03): Package diagnostic checks as modular tools inside a ReAct loop.

THE PROBLEM WE ARE SOLVING:
Customers send messy emails and ticket text with extra spaces, mixed casing, and trailing
newlines (e.g., `"  CTO@Globex.COM  "`, `"  503 outage on checkout-api \\n"`). If an agent
feeds uncleaned strings or wrong types into a prompt, routing and cost tracking break.

1. Part A shows the 4 core Python types (`str`, `int`, `float`, `bool`), `.strip()` /
   `.lower()`, and f-strings on a real support-ticket record.
2. Part B uses those exact building blocks to assemble the Triage Agent's `system_prompt`,
   `user_prompt`, and token/cost telemetry estimate.

Run this file:
    python module_01_python_agent_foundations/lessons/lesson_01_variables_prompts_and_state/example_01.py
"""

import sys


def build_triage_prompt_demo(customer_email: str, raw_ticket: str, max_steps: int = 4) -> tuple[str, int, float]:
    """Clean inputs, assemble the triage prompt, and return `(full_prompt, tokens, cost_usd)`."""
    agent_name = "SupportTriageBot"
    model_name = "simulated-reasoning-v1"
    temperature = 0.1   # Low temperature (near 0.0) keeps tool choices consistent and predictable
    strict_mode = True  # Flag indicating strict JSON output is required

    # Method chaining left-to-right: `.strip()` removes outer whitespace/newlines,
    # `.lower()` normalizes casing so `"CTO@Globex.COM"` matches `"cto@globex.com"`.
    clean_email = customer_email.strip().lower()
    clean_ticket = raw_ticket.strip()

    # Parenthesized multi-line string joining:
    # - Inside `( ... )`, placing strings on consecutive lines WITHOUT commas glues them into ONE `str`.
    #   (Warning: adding a comma would create a tuple instead of a string!)
    # - `{temperature:.1f}` formats the float with 1 digit after the decimal (`0.1`).
    # - Line 3 uses single quotes `'...'` so inner double quotes `"intent"` don't clash, and omits
    #   the `f` prefix so literal JSON braces `{ }` don't need to be doubled as `{{ }}`.
    system_prompt = (
        f"You are {agent_name} running on {model_name}.\n"
        f"Config -> temperature={temperature:.1f}, max_steps={max_steps}, strict_mode={strict_mode}\n"
        'Respond strictly in JSON format like: {"intent": "<category>", "confidence": 0.95}'
    )

    user_prompt = f"Customer: {clean_email}\nTicket: {clean_ticket}"
    # `\n\n` inserts two newlines (one visible blank line) between system instructions and ticket.
    full_prompt = f"{system_prompt}\n\n{user_prompt}"

    # Telemetry estimation:
    # - `//` is integer floor division (`len(full_prompt) // 4` drops the decimal remainder).
    # - `max(1, ...)` guarantees any non-empty prompt counts as at least 1 token.
    estimated_tokens = max(1, len(full_prompt) // 4)
    estimated_cost_usd = (estimated_tokens / 1000) * 0.0005
    return full_prompt, estimated_tokens, estimated_cost_usd


def interactive_sandbox() -> None:
    """Let the learner test prompt cleaning & token estimation with their own ticket."""
    print("\n=== INTERACTIVE SANDBOX (Lesson 01) ===")
    print("Enter a customer email & ticket to see cleaned prompt + token cost (Enter for defaults, 'q' to quit).")
    while True:
        try:
            raw_email = input("\nCustomer email [default: '  Dev@Indie.IO  ']: ")
            if raw_email.strip().lower() == "q":
                print("Exiting sandbox.")
                break
            if not raw_email.strip():
                raw_email = "  Dev@Indie.IO  "

            raw_ticket = input("Ticket text [default: '  My invoice shows a duplicate charge! \\n']: ")
            if raw_ticket.strip().lower() == "q":
                print("Exiting sandbox.")
                break
            if not raw_ticket.strip():
                raw_ticket = "  My invoice shows a duplicate charge! \n"
        except (EOFError, KeyboardInterrupt):
            print("\nExiting sandbox.")
            break

        prompt, tokens, cost = build_triage_prompt_demo(raw_email, raw_ticket)
        print("\n--- Generated Prompt ---")
        print(prompt)
        print(f"--- Telemetry: {len(prompt.split())} words | ~{tokens} tokens | ${cost:.6f} ---")


def main() -> None:
    """Entry point: runs Part A (core types), Part B (triage prompt), and optional sandbox."""
    # ------------------------------------------------------------------
    # PART A: Core Python Types & Cleaning in the Support-Triage Domain
    # ------------------------------------------------------------------
    # `=` is assignment: Python evaluates the right side and attaches the left name to it.
    raw_customer_email = "  CTO@Globex.COM  "  # `str` (string = text inside matching quotes)
    max_steps = 4                              # `int` (integer = whole number, no decimal point)
    sla_hours = 0.25                           # `float` (floating-point = decimal number, 15m SLA)
    is_enterprise = True                       # `bool` (boolean = only True or False, capital T/F)

    # Strings are immutable (cannot change in place). `.strip().lower()` returns a BRAND-NEW string.
    clean_email = raw_customer_email.strip().lower()

    # An f-string (`f"..."`) lets us insert Python expressions inside `{ }`.
    # `type(x).__name__` inspects the runtime type of `x` and extracts its short name (e.g. 'str').
    print("=== PART A: SUPPORT TICKET VARIABLES & TYPES ===")
    print(f"Customer: {clean_email} | Enterprise: {is_enterprise} | SLA: {sla_hours}h | MaxSteps: {max_steps}")
    print(
        f"Types -> email={type(clean_email).__name__}, max_steps={type(max_steps).__name__}, "
        f"sla_hours={type(sla_hours).__name__}, is_enterprise={type(is_enterprise).__name__}\n"
    )

    # ------------------------------------------------------------------
    # PART B: Building the Real Triage Agent Prompt & Telemetry
    # ------------------------------------------------------------------
    raw_ticket = "   Urgent: checkout-api returning 503 outage for all users!   \n"
    full_prompt, estimated_tokens, estimated_cost_usd = build_triage_prompt_demo(
        raw_customer_email, raw_ticket, max_steps=max_steps
    )
    # `.split()` breaks `full_prompt` on whitespace into a list of words; `len(...)` counts them.
    word_count = len(full_prompt.split())

    print("=== PART B: GENERATED TRIAGE AGENT PROMPT ===")
    print(full_prompt)
    print("\n=== TELEMETRY ESTIMATE ===")
    print(f"Words: {word_count}")
    print(f"Estimated tokens: {estimated_tokens}")
    # `:.6f` formats the tiny USD float to 6 decimal places (e.g. $0.000034).
    print(f"Estimated prompt cost: ${estimated_cost_usd:.6f}")

    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_sandbox()


# `__name__` equals `"__main__"` ONLY when you run this file directly (`python example_01.py`).
if __name__ == "__main__":
    main()
