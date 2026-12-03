"""Lesson 06 Exercise: Parse Tool Payloads & Prune Messages with Comprehensions.

Goal:
Practice parsing JSON strings safely with `try / except json.JSONDecodeError`
and extracting filtered fields cleanly using a list comprehension.

How to solve:
1. Complete `extract_tool_names` and `summarize_user_turns`.
2. Run this file to verify:
       python module_02_data_structures_and_tool_memory/lessons/lesson_06_comprehensions_json_and_context_windows/exercise_06.py
"""

import json


def extract_tool_names(raw_json_calls: list[str]) -> list[str]:
    """Parse a list of JSON strings like '{"tool": "search", "args": {}}' and return tool names.

    Step-by-step hints:
    1. Create `names: list[str] = []`.
    2. Loop over each `raw` string in `raw_json_calls`:
       - Inside `try:`, call `data = json.loads(raw)`.
       - Add `except json.JSONDecodeError: continue` to skip broken JSON safely.
       - Check `if isinstance(data, dict) and "tool" in data:` and append `str(data["tool"])`.
    3. Return `names`.
    """
    # TODO: Implement extract_tool_names
    raise NotImplementedError("Implement extract_tool_names()")


def summarize_user_turns(messages: list[dict[str, str]]) -> list[str]:
    """Use a list comprehension to return stripped content of all messages where role == 'user'.

    Hint: `[m["content"].strip() for m in messages if m.get("role") == "user"]`
    """
    # TODO: Implement summarize_user_turns
    raise NotImplementedError("Implement summarize_user_turns()")


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    raw = [
        '{"tool": "lookup_order", "args": {"id": 1}}',
        "not-valid-json",
        '{"args": {"id": 2}}',
        '{"tool": "issue_refund", "args": {"id": 1}}',
    ]
    assert extract_tool_names(raw) == ["lookup_order", "issue_refund"]

    msgs = [
        {"role": "system", "content": "Be helpful"},
        {"role": "user", "content": "  Hi agent  "},
        {"role": "assistant", "content": "Hello!"},
        {"role": "user", "content": "Check ticket #9\n"},
    ]
    assert summarize_user_turns(msgs) == ["Hi agent", "Check ticket #9"]
    print("All Lesson 06 checks passed!")


if __name__ == "__main__":
    run_checks()
