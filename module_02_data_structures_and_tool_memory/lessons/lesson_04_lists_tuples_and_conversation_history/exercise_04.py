"""Lesson 04 Exercise: Sliding Window & Audit Record Builder.

WHAT YOU ARE BUILDING:
Two core memory-management functions used in agent runtimes:
1. `trim_history(...)`: pins `messages[0]` (system prompt) and keeps as many recent messages
   as fit inside a total message count limit (`max_total_messages`).
2. `record_audit_event(...)`: appends an immutable `(step_number, tool_name, success)` tuple
   to an existing `audit_log` list in place.

WHY IT MATTERS:
Agents need bounded memory so prompts stay within context limits, and immutable audit tuples
so past tool actions cannot be altered accidentally later in the run.

HOW THE TESTS WORK:
`run_checks()` uses Python's `assert <condition>` statement. If a function returns the wrong
value or mutates the wrong type, Python raises `AssertionError` and stops.

HOW TO SOLVE:
1. Replace `raise NotImplementedError(...)` inside `trim_history` and `record_audit_event`
   with your code (`NotImplementedError` is a built-in placeholder error for unfinished functions).
2. Run this file until you see `All Lesson 04 checks passed!`:
       python module_02_data_structures_and_tool_memory/lessons/lesson_04_lists_tuples_and_conversation_history/exercise_04.py
"""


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
    """Self-test checks: `assert cond` verifies `cond` is True (otherwise raises AssertionError)."""
    msgs = ["sys", "u1", "a1", "u2", "a2"]
    assert trim_history(msgs, 3) == ["sys", "u2", "a2"]
    assert trim_history(msgs, 1) == ["sys"]
    assert trim_history(msgs, 10) == msgs
    assert trim_history([], 3) == []

    log: list[tuple[int, str, bool]] = []
    record_audit_event(log, "search_docs", True)
    record_audit_event(log, "run_sql", False)
    assert log == [(1, "search_docs", True), (2, "run_sql", False)]
    # `isinstance(value, tuple)` verifies the stored item is an immutable tuple, not a list.
    assert isinstance(log[0], tuple)
    print("All Lesson 04 checks passed!")


if __name__ == "__main__":
    run_checks()
