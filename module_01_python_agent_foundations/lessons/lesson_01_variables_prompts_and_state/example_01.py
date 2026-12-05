"""Lesson 01 Example: Python Variables & Types -> Prompt Templates & Telemetry.

WHAT WE ARE BUILDING:
1. Part A shows the 4 basic Python building blocks (`str`, `int`, `float`, `bool`),
   how `.strip()` cleans messy text, and how f-strings combine text + variables.
2. Part B uses those exact same building blocks to construct a real AI Agent prompt
   (`system_prompt` + `user_prompt`) and estimate its word count, token count, and USD cost.

WHY IT MATTERS:
Every AI agent starts by assembling clean configuration and prompt strings. Small mistakes
like uncleaned whitespace, wrong types, or unescaped JSON braces break agent prompts.

Run this file:
    python module_01_python_agent_foundations/lessons/lesson_01_variables_prompts_and_state/example_01.py
"""


def main() -> None:
    """Entry point function.

    Syntax breakdown:
    - `def` creates a named, reusable block of code called `main`.
    - `()` means `main` takes no input arguments.
    - `-> None` is a return type hint telling readers `main()` prints output and returns nothing.
    """
    # ------------------------------------------------------------------
    # PART A: Simple Python Basics (Variables, 4 Core Types, F-Strings)
    # ------------------------------------------------------------------
    # `=` is assignment: Python evaluates the right side and attaches the left name to it.
    learner_name = "  Asha  "   # `str` (string = text inside matching quotes)
    lessons_done = 1            # `int` (integer = whole number, no decimal point)
    hours_studied = 1.5         # `float` (floating-point = decimal number)
    is_ready = True             # `bool` (boolean = only True or False, capital T/F required)

    # Strings are immutable (cannot change in place). `.strip()` returns a BRAND-NEW string
    # with leading and trailing spaces/newlines removed, so we save it in `clean_name`.
    clean_name = learner_name.strip()

    # An f-string (`f"..."`) lets us insert Python expressions inside `{ }`.
    # `type(x).__name__` inspects the runtime type of `x` and extracts its short name (e.g. 'str').
    print("=== PART A: SIMPLE PYTHON BASICS ===")
    print(f"Welcome, {clean_name}! Lessons done: {lessons_done}, Hours: {hours_studied}, Ready: {is_ready}")
    print(
        f"Types -> name={type(clean_name).__name__}, lessons={type(lessons_done).__name__}, "
        f"hours={type(hours_studied).__name__}, ready={type(is_ready).__name__}\n"
    )

    # ------------------------------------------------------------------
    # PART B: Applying the Same Concepts to an AI Agent Prompt
    # ------------------------------------------------------------------
    # 1. Store agent settings using the exact 4 basic types:
    agent_name = "SupportTriageBot"
    model_name = "simulated-reasoning-v1"
    temperature = 0.1   # Low temperature (near 0.0) keeps tool choices consistent and predictable
    max_steps = 4       # Safety limit so an agent loop cannot run forever
    strict_mode = True  # Flag indicating strict JSON output is required

    # 2. Clean raw user input (`\n` at the end is a newline escape character)
    raw_user_ticket = "   My invoice #INV-9921 shows double charge on my card.   \n"
    clean_ticket = raw_user_ticket.strip()

    # 3. Parenthesized multi-line string joining:
    #    - Inside `( ... )`, placing strings on consecutive lines WITHOUT commas glues them into ONE `str`.
    #      (Warning: adding a comma would create a tuple instead of a string!)
    #    - `{temperature:.1f}` formats the float with 1 digit after the decimal (`0.1`).
    #    - Line 3 uses single quotes `'...'` so inner double quotes `"intent"` don't clash, and omits
    #      the `f` prefix so literal JSON braces `{ }` don't need to be doubled as `{{ }}`.
    system_prompt = (
        f"You are {agent_name} running on {model_name}.\n"
        f"Config -> temperature={temperature:.1f}, max_steps={max_steps}, strict_mode={strict_mode}\n"
        'Respond strictly in JSON format like: {"intent": "<category>", "confidence": 0.95}'
    )

    user_prompt = f"Customer Ticket: {clean_ticket}"
    # `\n\n` inserts two newlines (one visible blank line) between system instructions and user input.
    full_prompt = f"{system_prompt}\n\n{user_prompt}"

    # 4. Telemetry estimation:
    #    - `.split()` breaks `full_prompt` on whitespace into a list of words; `len(...)` counts them.
    #    - `//` is integer floor division (`len(full_prompt) // 4` drops the decimal remainder).
    #    - `max(1, ...)` guarantees any non-empty prompt counts as at least 1 token.
    word_count = len(full_prompt.split())
    estimated_tokens = max(1, len(full_prompt) // 4)
    estimated_cost_usd = (estimated_tokens / 1000) * 0.0005

    print("=== PART B: GENERATED AGENT PROMPT ===")
    print(full_prompt)
    print("\n=== TELEMETRY ESTIMATE ===")
    print(f"Words: {word_count}")
    print(f"Estimated tokens: {estimated_tokens}")
    # `:.6f` formats the tiny USD float to 6 decimal places (e.g. $0.000034).
    print(f"Estimated prompt cost: ${estimated_cost_usd:.6f}")


# `__name__` equals `"__main__"` ONLY when you run this file directly (`python example_01.py`).
# If another file imports a helper from here, `main()` will NOT auto-run.
if __name__ == "__main__":
    main()
