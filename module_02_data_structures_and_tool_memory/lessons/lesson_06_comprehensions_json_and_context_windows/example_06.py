"""Lesson 06 Example: Comprehensions & JSON -> Tool Parsing and Token Budgeting.

What this script demonstrates:
- Part A: List comprehensions, inline conditionals (`A if cond else B`), and `json.loads()`.
- Part B: Parsing structured LLM JSON tool calls, sorting mixed `dict[str, object]`
          memories with `sorted(..., key=lambda ..., reverse=True)`, greedy token packing,
          and formatting output with `json.dumps(..., indent=2)`.

Run this file:
    python module_02_data_structures_and_tool_memory/lessons/lesson_06_comprehensions_json_and_context_windows/example_06.py
"""

# Built-in standard library module for converting between JSON text and Python objects.
import json


def estimate_tokens(text: str) -> int:
    """Roughly estimate token count (~4 characters per token).

    Uses an inline conditional (`A if condition else B`):
    returns `max(1, len(text) // 4)` if `text.strip()` is non-empty, else `0`.
    """
    return max(1, len(text) // 4) if text.strip() else 0


def select_memories_within_budget(
    # `dict[str, object]` = dict with string keys and mixed value types (str, float, etc.)
    memories: list[dict[str, object]],
    max_tokens: int,
) -> list[dict[str, object]]:
    """Rank memories by score descending and greedily pack as many as fit in `max_tokens`."""
    # `sorted()` returns a NEW list; `key=lambda m: ...` extracts each item's score;
    # `reverse=True` puts highest scores first; `# type: ignore[arg-type]` silences mypy on `object`.
    ranked = sorted(memories, key=lambda m: float(m["score"]), reverse=True)  # type: ignore[arg-type]
    selected: list[dict[str, object]] = []
    used_tokens = 0

    for item in ranked:
        cost = estimate_tokens(str(item["text"]))
        if used_tokens + cost <= max_tokens:
            selected.append(item)
            used_tokens += cost
    return selected


def main() -> None:
    # ------------------------------------------------------------------
    # PART A: Simple Python Basics (Comprehension, json.loads, sorted)
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE COMPREHENSION & JSON BASICS ===")
    nums = [1, 2, 3, 4]
    # List comprehension: [transform for item in source if filter_condition]
    doubled_large = [n * 2 for n in nums if n > 2]
    print("Numbers > 2 doubled:", doubled_large)

    # JSON text ALWAYS uses double quotes `"` around keys and strings
    simple_json = '{"user": "Asha", "role": "engineer"}'
    parsed_user = json.loads(simple_json)  # "load string": JSON str -> Python dict
    print("Parsed user dict:", parsed_user["user"], "->", parsed_user["role"], "\n")

    # ------------------------------------------------------------------
    # PART B: Parsing Agent JSON Tool Calls & Token Budget Packing
    # ------------------------------------------------------------------
    print("=== PART B: JSON TOOL CALLS & CONTEXT BUDGETING ===")
    raw_model_response = '{"tool": "search_docs", "args": {"query": "rate limit 429", "limit": 3}}'
    tool_call = json.loads(raw_model_response)
    print("Parsed JSON tool call:", tool_call["tool"], "->", tool_call["args"])

    candidate_memories = [
        {"id": "m1", "score": 0.42, "text": "Old Slack chatter about lunch."},
        {"id": "m2", "score": 0.95, "text": "Runbook: HTTP 429 means enable exponential backoff."},
        {"id": "m3", "score": 0.81, "text": "Gateway burst cap is 120 requests per minute."},
    ]

    packed = select_memories_within_budget(candidate_memories, max_tokens=26)
    packed_ids = [m["id"] for m in packed]  # List comprehension extracts IDs cleanly
    print("Selected memory IDs within 26-token budget:", packed_ids)
    # `json.dumps(..., indent=2)` ("dump string") formats a Python object as pretty JSON text
    print("Formatted context JSON:\n" + json.dumps(packed, indent=2))


if __name__ == "__main__":
    main()
