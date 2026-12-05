"""Lesson 04 Example: Lists & Tuples -> Sliding Conversation History & Audit Logs.

WHAT WE ARE BUILDING:
1. Part A demonstrates core Python `list` operations (indexing `[0]` / `[-1]`, slicing `[-2:]`,
   `.append()`, `len()`) and `tuple` immutability + unpacking (`student, score = record`).
2. Part B applies those exact tools to two real AI Agent problems:
   - `apply_sliding_window()`: keeps index `0` (the system prompt) pinned forever while
     retaining only the newest `max_recent_turns` messages.
   - An immutable `(step, action, outcome)` audit log unpacked cleanly in a `for` loop.

WHY IT MATTERS:
LLMs are stateless—your Python runtime must resend conversation history on every turn.
Without a sliding window, long sessions blow past context limits and waste tokens; without
immutable tuple audit records, historical tool logs could be mutated accidentally.

HOW IT WORKS:
1. Check `if not messages:` so an empty list never crashes on `messages[0]`.
2. Split `messages[0]` (system prompt) from `messages[1:]` (conversation turns).
3. Guard `max_recent_turns <= 0` (avoiding Python's `-0:` slicing trap).
4. Concatenate `[system_message] + conversation[-max_recent_turns:]`.

Run this file:
    python module_02_data_structures_and_tool_memory/lessons/lesson_04_lists_tuples_and_conversation_history/example_04.py
"""


def apply_sliding_window(messages: list[str], max_recent_turns: int) -> list[str]:
    """Keep index 0 (system prompt) pinned, plus at most `max_recent_turns` trailing messages.

    Type hints explained:
    - `messages: list[str]` means a list whose items are strings.
    - `-> list[str]` means this function returns a brand-new list of strings.
    """
    # Empty lists are "falsy" in Python, so `if not messages:` checks `len(messages) == 0`.
    if not messages:
        return []

    system_message = messages[0]   # Index 0 is always the permanent system rules.
    conversation = messages[1:]    # Slice `[1:]` copies everything AFTER index 0.

    # Guard against `max_recent_turns <= 0` because `conversation[-0:]` equals `conversation[0:]`!
    if max_recent_turns <= 0:
        return [system_message]

    # Wrap `system_message` in `[...]` to make a 1-item list, then join with `+` (list concatenation).
    return [system_message] + conversation[-max_recent_turns:]


def main() -> None:
    """Entry point (`-> None` means main() prints output and returns nothing)."""
    # ------------------------------------------------------------------
    # PART A: Simple Python Basics (Lists, Indexing, Slicing, Tuples)
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE LIST & TUPLE BASICS ===")
    tasks = ["read_notes", "run_example"]
    tasks.append("solve_exercise")          # `.append()` mutates `tasks` in place at the end
    print("All tasks:", tasks)
    print("Total tasks len(tasks):", len(tasks))
    print("First task (index 0):", tasks[0])
    print("Last task (index -1):", tasks[-1])
    print("Last 2 tasks (slice [-2:]):", tasks[-2:])

    # Tuple = immutable (locked) record; unpacking splits positions into named variables
    record = ("Asha", 100)
    student, score = record
    print(f"Tuple unpacked -> student={student}, score={score}\n")

    # ------------------------------------------------------------------
    # PART B: Agent Sliding Context Window & Immutable Audit Log
    # ------------------------------------------------------------------
    print("=== PART B: AGENT CONTEXT WINDOW & AUDIT LOG ===")
    # Stateless LLMs require resending relevant history on every turn.
    history = [
        "system: You are an Ops Agent. Never expose secrets.",
        "user: Check auth service",
        "tool: auth-api=healthy",
        "assistant: Auth service is healthy.",
        "user: Now check billing service",
        "tool: billing-api=degraded",
    ]

    # Type hint `list[tuple[int, str, str]]` = list of 3-item tuples `(step, action, outcome)`.
    audit_log: list[tuple[int, str, str]] = [
        (1, "check_auth", "healthy"),
        (2, "check_billing", "degraded"),
    ]

    trimmed = apply_sliding_window(history, max_recent_turns=3)

    print("Trimmed Context Window (system + last 3 turns):")
    for msg in trimmed:
        print(f"  {msg}")

    print("\nImmutable Audit Log:")
    # Tuple unpacking right inside the `for` loop header:
    for step, action, outcome in audit_log:
        print(f"  Step {step}: {action} -> {outcome}")


# Only run `main()` when this file is executed directly (not when imported by another script).
if __name__ == "__main__":
    main()
