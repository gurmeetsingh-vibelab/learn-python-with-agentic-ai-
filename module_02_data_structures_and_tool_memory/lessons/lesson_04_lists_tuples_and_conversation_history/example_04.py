"""Lesson 04 Example: Lists & Tuples -> Sliding Conversation History & Audit Logs.

Run this file:
    python module_02_data_structures_and_tool_memory/lessons/lesson_04_lists_tuples_and_conversation_history/example_04.py
"""


def apply_sliding_window(messages: list[str], max_recent_turns: int) -> list[str]:
    """Keep index 0 (system prompt) pinned, plus at most `max_recent_turns` trailing messages."""
    if not messages:
        return []
    system_message = messages[0]       # Always preserve system rules at index 0
    conversation = messages[1:]        # Everything after the system message
    if max_recent_turns <= 0:
        return [system_message]
    return [system_message] + conversation[-max_recent_turns:]


def main() -> None:
    # ------------------------------------------------------------------
    # PART A: Simple Python Basics (Lists, Indexing, Slicing, Tuples)
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE LIST & TUPLE BASICS ===")
    tasks = ["read_notes", "run_example"]
    tasks.append("solve_exercise")
    print("All tasks:", tasks)
    print("First task (index 0):", tasks[0])
    print("Last task (index -1):", tasks[-1])
    print("Last 2 tasks (slice [-2:]):", tasks[-2:])

    # Tuple = immutable record; unpacking assigns values cleanly
    record = ("Asha", 100)
    student, score = record
    print(f"Tuple unpacked -> student={student}, score={score}\n")

    # ------------------------------------------------------------------
    # PART B: Agent Sliding Context Window & Immutable Audit Log
    # ------------------------------------------------------------------
    print("=== PART B: AGENT CONTEXT WINDOW & AUDIT LOG ===")
    history = [
        "system: You are an Ops Agent. Never expose secrets.",
        "user: Check auth service",
        "tool: auth-api=healthy",
        "assistant: Auth service is healthy.",
        "user: Now check billing service",
        "tool: billing-api=degraded",
    ]

    # Immutable audit log entries as tuples: (step, action, outcome)
    audit_log: list[tuple[int, str, str]] = [
        (1, "check_auth", "healthy"),
        (2, "check_billing", "degraded"),
    ]

    trimmed = apply_sliding_window(history, max_recent_turns=3)

    print("Trimmed Context Window (system + last 3 turns):")
    for msg in trimmed:
        print(f"  {msg}")

    print("\nImmutable Audit Log:")
    for step, action, outcome in audit_log:
        print(f"  Step {step}: {action} -> {outcome}")


if __name__ == "__main__":
    main()
