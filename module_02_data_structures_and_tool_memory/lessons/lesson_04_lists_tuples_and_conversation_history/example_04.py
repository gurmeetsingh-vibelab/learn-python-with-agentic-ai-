"""Lesson 04 Example: Lists, Tuples & Sequence Methods -> Sliding Conversation History.

THE BIG PICTURE:
This lesson is Step 1 of 3 in building the Module 02 Memory & Tool Dispatcher project
(`project_memory_and_tool_dispatcher`). Before an agent can dispatch tools or budget tokens,
it needs ordered working memory (a mutable `list` of messages) and a tamper-resistant audit
log (a `list` of immutable `tuple` records).

THE PROBLEM WE ARE SOLVING:
LLMs are stateless—your Python runtime must resend conversation history on every turn.
Without a sliding window, long sessions blow past context limits and waste tokens; without
immutable tuple audit records, historical tool logs could be mutated accidentally.

HOW IT WORKS:
1. Part A demonstrates core `list` methods (`.append()`, `.extend()`, `.insert()`, `.pop()`,
   `.copy()`), indexing (`[0]`, `[-1]`), slicing (`[-2:]`, `[::-1]`), and `tuple` methods
   (`.count()`, `.index()`, unpacking) using agent messages and audit records.
2. Part B applies those tools to `apply_sliding_window()` (pinning index `0` as the system
   prompt while keeping only the newest `max_recent_turns` messages) and an audit trail.
3. An interactive sandbox at the end lets you experiment with different window sizes.

Run this file:
    python module_02_data_structures_and_tool_memory/lessons/lesson_04_lists_tuples_and_conversation_history/example_04.py
"""

import sys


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


def demo_list_and_tuple_basics() -> None:
    """Part A: Demonstrate list methods, slicing, copying, and tuple unpacking/methods."""
    print("=== PART A1: LIST CREATION & MUTATION METHODS ===")
    working_memory = ["system: Never expose API keys."]
    working_memory.append("user: Check auth service")               # Add 1 item at the end
    working_memory.extend(["tool: auth=ok", "assistant: Healthy"]) # Add multiple items individually
    working_memory.insert(1, "system: Keep replies concise")       # Insert at index 1

    backup_memory = working_memory.copy()   # Independent shallow copy (mutating backup won't change original)
    discarded = backup_memory.pop()         # `.pop()` removes & returns the last item
    print("Working memory count len():", len(working_memory))
    print("Pinned system prompt [0]:  ", working_memory[0])
    print("Newest message [-1]:       ", working_memory[-1])
    print("Last 2 turns (slice [-2:]):", working_memory[-2:])
    print("Popped from backup copy:   ", discarded, "| Original len still:", len(working_memory))

    print("\n=== PART A2: TUPLE IMMUTABILITY, METHODS & UNPACKING ===")
    # Tuples `( ... )` are immutable (locked). Methods: `.count(x)` and `.index(x)`.
    audit_entry = (1, "query_metrics", "ok")
    step, tool_name, status = audit_entry   # Unpack all 3 positions into variables
    print(f"Unpacked tuple -> step={step}, tool={tool_name}, status={status}")
    print("Tuple .count('ok'):", audit_entry.count("ok"), "| .index('query_metrics'):", audit_entry.index("query_metrics"))

    # 1-item tuple MUST have a trailing comma `(item,)`, otherwise `(item)` is just `item`!
    single_tag = ("p1_incident",)
    print("1-item tuple type:", type(single_tag).__name__, "\n")


def interactive_sandbox(history: list[str]) -> None:
    """Let the learner test sliding-window sizes interactively."""
    print("\n=== INTERACTIVE SANDBOX: SLIDING WINDOW ===")
    print("Test how `apply_sliding_window()` trims a 6-message agent history.")
    print("Enter a window size (e.g. 0, 2, 4), press Enter for default (2), or 'q' to quit.")

    while True:
        try:
            raw = input("\nmax_recent_turns [2] (or 'q' to quit): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting sandbox.")
            break

        if raw.lower() == "q":
            print("Exiting sandbox.")
            break

        turns = 2 if raw == "" else None
        if turns is None:
            try:
                turns = int(raw)
            except ValueError:
                print(f"Invalid integer {raw!r}. Enter a whole number like 2, or 'q' to quit.")
                continue

        windowed = apply_sliding_window(history, max_recent_turns=turns)
        print(f"Kept {len(windowed)}/{len(history)} messages (max_recent_turns={turns}):")
        # `enumerate(windowed)` yields `(index, item)` pairs cleanly without a manual counter.
        for idx, msg in enumerate(windowed):
            print(f"  [{idx}] {msg}")


def main() -> None:
    """Entry point (`-> None` means main() prints output and returns nothing)."""
    demo_list_and_tuple_basics()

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

    # Type hint `list[tuple[int, str, str]]` = list of 3-item tuples `(step, action, outcome)`.
    audit_log: list[tuple[int, str, str]] = [
        (1, "check_auth", "healthy"),
        (2, "check_billing", "degraded"),
    ]

    trimmed = apply_sliding_window(history, max_recent_turns=3)

    print("Trimmed Context Window (system + last 3 turns):")
    for idx, msg in enumerate(trimmed):
        print(f"  [{idx}] {msg}")

    print("\nImmutable Audit Log:")
    # Tuple unpacking right inside the `for` loop header:
    for step, action, outcome in audit_log:
        print(f"  Step {step}: {action} -> {outcome}")

    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_sandbox(history)


# Only run `main()` when this file is executed directly (not when imported by another script).
if __name__ == "__main__":
    main()
