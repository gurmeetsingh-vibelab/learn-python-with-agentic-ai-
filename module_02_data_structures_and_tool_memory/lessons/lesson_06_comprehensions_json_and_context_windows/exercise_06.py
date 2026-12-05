"""Lesson 06 Exercise: Parse Tool Payloads & Prune Messages with Comprehensions.

WHAT YOU ARE BUILDING:
Two everyday agent data-processing functions:
1. `extract_tool_names(...)`: parses a list of raw JSON strings safely using
   `try / except json.JSONDecodeError` and `isinstance(data, dict)`, returning valid tool names.
2. `summarize_user_turns(...)`: uses a list comprehension to filter `"user"` messages
   and strip surrounding whitespace.

WHY IT MATTERS:
LLMs sometimes emit malformed JSON or omit expected keys; your parser must skip bad payloads
cleanly without crashing the runtime. List comprehensions keep message-filtering code concise.

HOW THE TESTS WORK:
`run_checks()` runs `assert` checks against valid JSON, broken JSON, missing keys, and
whitespace-padded user messages.

HOW TO SOLVE:
1. Replace `raise NotImplementedError(...)` inside `extract_tool_names` and
   `summarize_user_turns` with your implementation.
2. Run this file until you see `All Lesson 06 checks passed!`:
       python module_02_data_structures_and_tool_memory/lessons/lesson_06_comprehensions_json_and_context_windows/exercise_06.py
"""

import json


def extract_tool_names(raw_json_calls: list[str]) -> list[str]:
    """Parse JSON strings like '{"tool": "search", "args": {}}' and return tool names.

    Worked Example:
    - `'{"tool": "lookup_order", "args": {"id": 1}}'` -> keeps `"lookup_order"`
    - `"not-valid-json"` -> raises `json.JSONDecodeError` -> skipped!
    - `'{"args": {"id": 2}}'` -> valid JSON dict, but no `"tool"` key -> skipped!

    Step-by-step hints:
    1. Create `names: list[str] = []`.
    2. Loop `for raw in raw_json_calls:`:
       - Inside `try:`, call `data = json.loads(raw)`.
       - Add `except json.JSONDecodeError: continue` to skip broken JSON safely.
       - Check `if isinstance(data, dict) and "tool" in data:` and `names.append(str(data["tool"]))`.
         (Checking `isinstance(data, dict)` prevents errors if JSON parses into a list or int!)
    3. `return names`.
    """
    # TODO: Implement extract_tool_names
    raise NotImplementedError("Implement extract_tool_names()")


def summarize_user_turns(messages: list[dict[str, str]]) -> list[str]:
    """Use a list comprehension to return stripped content of all messages where role == 'user'.

    Worked Example:
    - Input: `[{"role": "system", "content": "Be helpful"}, {"role": "user", "content": "  Hi agent  "}]`
    - Output: `["Hi agent"]`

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
