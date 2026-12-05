"""Lesson 06 Exercise: Parse Tool Payloads & Prune Messages with Comprehensions.

THE BIG PICTURE:
This exercise is Step 3 of 3 in the Module 02 Memory & Tool Dispatcher project
(`project_memory_and_tool_dispatcher`). Here you build the defensive JSON tool-call
parser and comprehension-based message filter used right before dispatching tools and
packing the context window.

THE PROBLEM WE ARE SOLVING:
1. `extract_tool_names(...)`: parses a list of raw JSON strings safely using
   `try / except json.JSONDecodeError` and `isinstance(data, dict)`, returning valid tool names.
2. `summarize_user_turns(...)`: uses a list comprehension to filter `"user"` messages
   and strip surrounding whitespace.

HOW THE TESTS WORK:
`run_checks()` prints `[PASS]` or `[FAIL]` for each assertion. If a stub still raises
`NotImplementedError`, it prints a `[TODO]` hint and exits with code 1. Once all checks
pass, a Live Scenario Demo and interactive playground run automatically.

HOW TO SOLVE:
1. Replace `raise NotImplementedError(...)` inside `extract_tool_names` and
   `summarize_user_turns` with your implementation.
2. Run this file until you see `All Lesson 06 checks passed!`:
       python module_02_data_structures_and_tool_memory/lessons/lesson_06_comprehensions_json_and_context_windows/exercise_06.py
"""

import json
import sys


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
    msgs = [
        {"role": "system", "content": "Be helpful"},
        {"role": "user", "content": "  Hi agent  "},
        {"role": "assistant", "content": "Hello!"},
        {"role": "user", "content": "Check ticket #9\n"},
    ]
    try:
        assert extract_tool_names(raw) == ["lookup_order", "issue_refund"]
        print("[PASS] extract_tool_names() parses valid JSON dicts and skips malformed payloads")
        assert summarize_user_turns(msgs) == ["Hi agent", "Check ticket #9"]
        print("[PASS] summarize_user_turns() filters user turns and strips whitespace")
    except NotImplementedError as err:
        print(f"[TODO] {err} — replace the TODO stub in exercise_06.py and re-run.")
        sys.exit(1)
    except AssertionError as err:
        print(f"[FAIL] {err}")
        sys.exit(1)

    print("All Lesson 06 checks passed!")


def run_live_demo() -> None:
    """Demonstrate the learner's functions on a realistic LLM output batch."""
    print("\n=== LIVE SCENARIO DEMO: JSON TOOL PARSING & USER TURN SUMMARY ===")
    model_outputs = [
        '{"tool": "search_runbook", "args": {"topic": "429"}}',
        "{broken-json",
        '{"tool": "query_metrics", "args": {"service": "auth"}}',
    ]
    print("Valid tool calls extracted:", extract_tool_names(model_outputs))

    transcript = [
        {"role": "system", "content": "You are an Incident Agent."},
        {"role": "user", "content": "  Investigate 503 spike  "},
        {"role": "assistant", "content": "Checking metrics now."},
    ]
    print("User turns summary:", summarize_user_turns(transcript))


def interactive_playground() -> None:
    """Interactive playground to test `extract_tool_names()` on custom JSON strings."""
    print("\n=== INTERACTIVE PLAYGROUND ===")
    default_json = '{"tool": "query_metrics", "args": {"service": "auth"}}'
    print("Paste a raw JSON tool payload (Enter for default, 'q' to quit):")
    while True:
        try:
            raw = input(f"json [{default_json}]: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting playground.")
            break
        if raw.lower() == "q":
            break
        payload = default_json if raw == "" else raw
        print("Extracted tool names:", extract_tool_names([payload]))


if __name__ == "__main__":
    run_checks()
    run_live_demo()
    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_playground()
