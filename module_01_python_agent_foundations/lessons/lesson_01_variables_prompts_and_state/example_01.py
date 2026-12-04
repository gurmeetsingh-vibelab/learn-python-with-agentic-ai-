"""Lesson 01 Example: Python Variables & Types -> Prompt Templates & Telemetry.

What this script demonstrates:
- Part A: Variables, the 4 core types (str, int, float, bool), `.strip()`, `type().__name__`, and f-strings.
- Part B: Building a clean agent system/user prompt and estimating words, tokens, and API cost.

Run this file:
    python module_01_python_agent_foundations/lessons/lesson_01_variables_prompts_and_state/example_01.py
"""


def main() -> None:
    """`def` defines a reusable function; `-> None` means it prints output and returns nothing."""
    # ------------------------------------------------------------------
    # PART A: Simple Python Basics (Variables, 4 Core Types, F-Strings)
    # ------------------------------------------------------------------
    learner_name = "  Asha  "   # str (text) with accidental extra spaces
    lessons_done = 1            # int (whole number)
    hours_studied = 1.5         # float (decimal number)
    is_ready = True             # bool (True or False — capital T / F required)

    # Strings are immutable: .strip() returns a NEW string without leading/trailing spaces
    clean_name = learner_name.strip()

    # f"..." (f-string) embeds variables directly inside { }; type(x).__name__ gets the type name
    print("=== PART A: SIMPLE PYTHON BASICS ===")
    print(f"Welcome, {clean_name}! Lessons done: {lessons_done}, Hours: {hours_studied}, Ready: {is_ready}")
    print(
        f"Types -> name={type(clean_name).__name__}, lessons={type(lessons_done).__name__}, "
        f"hours={type(hours_studied).__name__}, ready={type(is_ready).__name__}\n"
    )

    # ------------------------------------------------------------------
    # PART B: Applying the Same Concepts to an AI Agent Prompt
    # ------------------------------------------------------------------
    # 1. Agent configuration using the exact same 4 basic types
    agent_name = "SupportTriageBot"
    model_name = "simulated-reasoning-v1"
    temperature = 0.1   # Low temperature keeps tool choices consistent
    max_steps = 4       # Hard limit so the agent cannot loop forever
    strict_mode = True

    # 2. Clean raw user input (`\n` at the end represents a newline character)
    raw_user_ticket = "   My invoice #INV-9921 shows double charge on my card.   \n"
    clean_ticket = raw_user_ticket.strip()

    # 3. Parenthesized multi-line string joining (no commas = joined into ONE str!).
    #    Line 1-2 use `:.1f` (1 decimal place). Line 3 uses single quotes without `f` so JSON `{ }` stay literal.
    system_prompt = (
        f"You are {agent_name} running on {model_name}.\n"
        f"Config -> temperature={temperature:.1f}, max_steps={max_steps}, strict_mode={strict_mode}\n"
        'Respond strictly in JSON format like: {"intent": "<category>", "confidence": 0.95}'
    )

    user_prompt = f"Customer Ticket: {clean_ticket}"
    full_prompt = f"{system_prompt}\n\n{user_prompt}"   # `\n\n` inserts a blank line between sections

    # 4. Estimate words (.split() splits on whitespace), tokens (`//` drops decimals), and USD cost
    word_count = len(full_prompt.split())
    estimated_tokens = max(1, len(full_prompt) // 4)
    estimated_cost_usd = (estimated_tokens / 1000) * 0.0005

    print("=== PART B: GENERATED AGENT PROMPT ===")
    print(full_prompt)
    print("\n=== TELEMETRY ESTIMATE ===")
    print(f"Words: {word_count}")
    print(f"Estimated tokens: {estimated_tokens}")
    # `:.6f` formats the float to 6 decimal places (e.g., $0.000034)
    print(f"Estimated prompt cost: ${estimated_cost_usd:.6f}")


# Run main() only when executed directly (`python example_01.py`), not when imported.
if __name__ == "__main__":
    main()
