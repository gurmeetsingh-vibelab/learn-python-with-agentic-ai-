"""Lesson 04 Exercise: Sliding Window & Audit Record Builder.

Goal:
Practice list slicing (`messages[0]`, `messages[1:]`, `[-k:]`), list concatenation (`+`),
and building/appending immutable tuples `(a, b, c)`.

How to solve:
1. Complete `trim_history` and `record_audit_event`.
2. Run this file to verify:
       python module_02_data_structures_and_tool_memory/lessons/lesson_04_lists_tuples_and_conversation_history/exercise_04.py
"""


def trim_history(messages: list[str], max_total_messages: int) -> list[str]:
    """Keep the first message (system prompt) and as many most-recent messages as fit.

    Step-by-step hints:
    1. If `not messages` or `max_total_messages <= 0`: return `[]`.
    2. If `max_total_messages == 1`: return `[messages[0]]`.
    3. Otherwise, how many recent non-system messages can fit? `keep_recent = max_total_messages - 1`.
    4. Slice `messages[1:][-keep_recent:]` and combine `[messages[0]] + ...`.
    """
    # TODO: Implement trim_history
    raise NotImplementedError("Implement trim_history()")


def record_audit_event(audit_log: list[tuple[int, str, bool]], tool_name: str, success: bool) -> None:
    """Append a new immutable tuple `(next_step_number, tool_name, success)` to `audit_log`.

    Step-by-step hints:
    1. Calculate `next_step_number = len(audit_log) + 1`.
    2. Build the tuple `(next_step_number, tool_name, success)`.
    3. Append it to `audit_log` using `audit_log.append(...)`. (This function returns None.)
    """
    # TODO: Implement record_audit_event
    raise NotImplementedError("Implement record_audit_event()")


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    msgs = ["sys", "u1", "a1", "u2", "a2"]
    assert trim_history(msgs, 3) == ["sys", "u2", "a2"]
    assert trim_history(msgs, 1) == ["sys"]
    assert trim_history(msgs, 10) == msgs
    assert trim_history([], 3) == []

    log: list[tuple[int, str, bool]] = []
    record_audit_event(log, "search_docs", True)
    record_audit_event(log, "run_sql", False)
    assert log == [(1, "search_docs", True), (2, "run_sql", False)]
    assert isinstance(log[0], tuple)
    print("All Lesson 04 checks passed!")


if __name__ == "__main__":
    run_checks()
