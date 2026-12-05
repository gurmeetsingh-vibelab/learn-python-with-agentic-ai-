"""Lesson 04 Exercise: Sliding Window & Audit Record Builder.

THE BIG PICTURE:
This exercise is Step 1 of 3 in the Module 02 Memory & Tool Dispatcher project
(`project_memory_and_tool_dispatcher`). Here you build the exact list-slicing memory
trimmer and immutable tuple audit-log recorder that keep an agent's runtime bounded
and accountable.

THE PROBLEM WE ARE SOLVING:
1. `trim_history(...)`: pins `messages[0]` (system prompt) and keeps as many recent messages
   as fit inside a total message count limit (`max_total_messages`).
2. `record_audit_event(...)`: appends an immutable `(step_number, tool_name, success)` tuple
   to an existing `audit_log` list in place.

HOW THE TESTS WORK:
`run_checks()` runs each check and prints `[PASS]` or `[FAIL]`. If a function still raises
`NotImplementedError`, it prints a `[TODO]` hint and exits with code 1. Once all checks
pass, a Live Scenario Demo and interactive playground run automatically.

HOW TO SOLVE:
1. Replace `raise NotImplementedError(...)` inside `trim_history` and `record_audit_event`
   with your code (`NotImplementedError` is a built-in placeholder error for unfinished functions).
2. Run this file until you see `All Lesson 04 checks passed!`:
       python module_02_data_structures_and_tool_memory/lessons/lesson_04_lists_tuples_and_conversation_history/exercise_04.py
"""

import sys


def trim_history(messages: list[str], max_total_messages: int) -> list[str]:
    """Keep index 0 (system prompt) plus as many most-recent messages as fit within `max_total_messages`.

    Difference from example_04.py:
    - `max_total_messages` counts the ENTIRE returned list (including `messages[0]`),
      NOT just the recent messages after index 0!

    Worked Example:
    - Input: `messages = ["sys", "u1", "a1", "u2", "a2"]`, `max_total_messages = 3`
    - "sys" takes 1 slot, leaving `keep_recent = 3 - 1 = 2` slots for recent turns.
    - `messages[1:]` is `["u1", "a1", "u2", "a2"]`; `[-2:]` is `["u2", "a2"]`.
    - Return: `["sys", "u2", "a2"]` (total length == 3).

    Step-by-step hints:
    1. Handle empty/non-positive edge cases: `if not messages or max_total_messages <= 0: return []`
    2. If `max_total_messages == 1`: only the system prompt fits -> `return [messages[0]]`
       (Note: `[messages[0]]` wraps the string in a 1-item list; without `[ ]`, `str + list` fails!)
    3. Otherwise compute `keep_recent = max_total_messages - 1`.
    4. Use chained slicing `messages[1:][-keep_recent:]` and join with `[messages[0]] + ...`.
    """
    # TODO: Implement trim_history
    raise NotImplementedError("Implement trim_history()")


def record_audit_event(audit_log: list[tuple[int, str, bool]], tool_name: str, success: bool) -> None:
    """Append an immutable tuple `(next_step_number, tool_name, success)` to `audit_log`.

    Note on `-> None`:
    This function mutates the caller's `audit_log` list directly using `.append(...)`
    and does NOT `return` a value.

    Worked Example:
    - Start with `log = []`
    - `record_audit_event(log, "search_docs", True)` -> `log` becomes `[(1, "search_docs", True)]`
    - `record_audit_event(log, "run_sql", False)`    -> `log` becomes `[(1, "search_docs", True), (2, "run_sql", False)]`

    Step-by-step hints:
    1. If `audit_log` currently has 0 items, the first step should be `1`:
       `next_step_number = len(audit_log) + 1`.
    2. Create a 3-item tuple: `event = (next_step_number, tool_name, success)`.
    3. Append it in place: `audit_log.append(event)`.
    """
    # TODO: Implement record_audit_event
    raise NotImplementedError("Implement record_audit_event()")


def run_checks() -> None:
    """Self-test checks: verify both functions and report friendly [PASS]/[FAIL]/[TODO] status."""
    msgs = ["sys", "u1", "a1", "u2", "a2"]
    try:
        assert trim_history(msgs, 3) == ["sys", "u2", "a2"], "Expected ['sys', 'u2', 'a2'] for limit 3"
        print("[PASS] trim_history(msgs, 3) keeps system prompt + 2 newest turns")
        assert trim_history(msgs, 1) == ["sys"], "Expected ['sys'] for limit 1"
        print("[PASS] trim_history(msgs, 1) keeps only system prompt")
        assert trim_history(msgs, 10) == msgs, "Expected full list when limit >= len(msgs)"
        print("[PASS] trim_history(msgs, 10) keeps all messages")
        assert trim_history([], 3) == [], "Expected [] for empty input"
        print("[PASS] trim_history([], 3) handles empty history safely")

        log: list[tuple[int, str, bool]] = []
        record_audit_event(log, "search_docs", True)
        record_audit_event(log, "run_sql", False)
        assert log == [(1, "search_docs", True), (2, "run_sql", False)], f"Unexpected log: {log}"
        assert isinstance(log[0], tuple), "Each audit entry must be an immutable tuple"
        print("[PASS] record_audit_event() appends numbered immutable tuples in place")
    except NotImplementedError as err:
        print(f"[TODO] {err} — replace the TODO stub in exercise_04.py and re-run.")
        sys.exit(1)
    except AssertionError as err:
        print(f"[FAIL] {err}")
        sys.exit(1)

    print("All Lesson 04 checks passed!")


def run_live_demo() -> None:
    """Demonstrate the learner's functions in a realistic incident-response scenario."""
    print("\n=== LIVE SCENARIO DEMO: BOUNDED MEMORY & AUDIT LOG ===")
    session = [
        "system: You are an Incident Agent.",
        "user: Check auth latency",
        "tool: auth p99=120ms",
        "user: Check billing errors",
        "tool: billing 5xx=4.2%",
    ]
    bounded = trim_history(session, max_total_messages=3)
    print("Bounded context (limit=3):", bounded)

    audit: list[tuple[int, str, bool]] = []
    record_audit_event(audit, "query_metrics", True)
    record_audit_event(audit, "restart_service", False)
    print("Audit log:", audit)


def interactive_playground() -> None:
    """Interactive playground to test `trim_history()` with custom limits."""
    print("\n=== INTERACTIVE PLAYGROUND ===")
    sample = ["system: Rules", "user: Turn 1", "tool: Obs 1", "user: Turn 2", "tool: Obs 2"]
    print("Sample history has 5 messages. Press Enter for default (3), or 'q' to quit.")
    while True:
        try:
            raw = input("max_total_messages [3] (or 'q'): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting playground.")
            break
        if raw.lower() == "q":
            break
        try:
            limit = 3 if raw == "" else int(raw)
        except ValueError:
            print(f"Please enter an integer (got {raw!r}).")
            continue
        print("Result:", trim_history(sample, limit))


if __name__ == "__main__":
    run_checks()
    run_live_demo()
    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_playground()
