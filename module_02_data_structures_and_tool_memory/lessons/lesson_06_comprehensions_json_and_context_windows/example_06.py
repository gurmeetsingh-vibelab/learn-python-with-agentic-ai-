"""Lesson 06 Example: Comprehensions, JSON & Sorting -> Tool Parsing & Token Budgeting.

THE BIG PICTURE:
This lesson is Step 3 of 3 in building the Module 02 Memory & Tool Dispatcher project
(`project_memory_and_tool_dispatcher`). With ordered working memory (Lesson 04) and a
safe tool registry (Lesson 05) in place, the runtime must parse JSON tool calls from the
LLM and pack the highest-scoring memories inside a strict `max_tokens` budget.

THE PROBLEM WE ARE SOLVING:
LLMs communicate tool calls in JSON and operate under strict token limits. Knowing how to
parse JSON safely (`json.loads` + `try/except`), transform data with list/dict/set
comprehensions, and rank memories with `sorted(..., key=lambda ...)` keeps your agent
both reliable and cost-efficient.

HOW IT WORKS:
1. Part A demonstrates list, dict, and set comprehensions, generator expressions (`sum(...)`),
   and `json.loads()` / `json.dumps()` using relevance scores and JSON tool requests.
2. Part B uses `estimate_tokens()` (inline conditional) and `select_memories_within_budget()`
   (`sorted(..., key=lambda ..., reverse=True)`) to pack memories within `max_tokens`.
3. An interactive sandbox at the end lets you experiment with different token budgets.

Run this file:
    python module_02_data_structures_and_tool_memory/lessons/lesson_06_comprehensions_json_and_context_windows/example_06.py
"""

# Built-in standard library module for converting between JSON text and Python objects.
import json
import sys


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


def demo_comprehensions_and_json() -> None:
    """Part A: Demonstrate list/dict/set comprehensions and JSON loads/dumps with error handling."""
    print("=== PART A1: COMPREHENSIONS (LIST, DICT, SET) ===")
    memory_scores = [0.35, 0.92, 0.78, 0.20]
    # List comprehension with filter: [transform for item in source if condition]
    relevant_pct = [round(score * 100) for score in memory_scores if score >= 0.5]
    # List comprehension with `if/else` mapping at the FRONT:
    score_labels = ["high" if score >= 0.8 else "normal" for score in memory_scores]
    print("Relevant memory scores (%):", relevant_pct)
    print("Score tier labels:         ", score_labels)

    sample_events = [("m1", "user"), ("m2", "tool"), ("m3", "tool")]
    # Dict comprehension `{k: v for ...}` and Set comprehension `{x for ...}`
    role_by_id = {mem_id: role for mem_id, role in sample_events}
    unique_roles = {role for _, role in sample_events}
    print("Dict comp role_by_id:      ", role_by_id)
    print("Set comp unique_roles:     ", sorted(unique_roles))

    print("\n=== PART A2: JSON PARSING (json.loads / json.dumps) ===")
    # JSON text ALWAYS uses double quotes `"` and lowercase `true`/`false`/`null`.
    simple_json = '{"tool": "query_metrics", "service": "billing-api", "strict": true}'
    parsed_call = json.loads(simple_json)  # "load string": JSON str -> Python dict
    print("Parsed tool request:", parsed_call["tool"], "->", parsed_call["service"])
    print("Canonical JSON (sort_keys=True):", json.dumps(parsed_call, sort_keys=True), "\n")


def interactive_sandbox(candidate_memories: list[dict[str, object]]) -> None:
    """Let the learner test how different `max_tokens` budgets pack ranked memories."""
    print("\n=== INTERACTIVE SANDBOX: TOKEN BUDGET PACKER ===")
    print("Candidate memories and estimated token costs:")
    for m in candidate_memories:
        print(f"  {m['id']} (score={m['score']}, ~{estimate_tokens(str(m['text']))} tok): {m['text']}")
    print("Enter a token budget (e.g. 12, 26, 40), Enter for default (20), or 'q' to quit.")

    while True:
        try:
            raw = input("\nmax_tokens [20] (or 'q'): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting sandbox.")
            break

        if raw.lower() == "q":
            print("Exiting sandbox.")
            break

        budget = 20 if raw == "" else None
        if budget is None:
            try:
                budget = int(raw)
            except ValueError:
                print(f"Invalid integer {raw!r}. Enter a whole number like 20, or 'q' to quit.")
                continue

        packed = select_memories_within_budget(candidate_memories, max_tokens=budget)
        # Generator expression `(estimate_tokens(...) for m in packed)` inside `sum(...)`
        used = sum(estimate_tokens(str(m["text"])) for m in packed)
        print(f"Packed {[m['id'] for m in packed]} -> {used}/{budget} tokens used.")


def main() -> None:
    """Entry point demonstrating comprehensions, JSON parsing, and token budgeting."""
    demo_comprehensions_and_json()

    # ------------------------------------------------------------------
    # PART B: Parsing Agent JSON Tool Calls & Token Budget Packing
    # ------------------------------------------------------------------
    print("=== PART B: JSON TOOL CALLS & CONTEXT BUDGETING ===")
    raw_model_response = '{"tool": "search_docs", "args": {"query": "rate limit 429", "limit": 3}}'
    tool_call = json.loads(raw_model_response)
    print("Parsed JSON tool call:", tool_call["tool"], "->", tool_call["args"])

    candidate_memories: list[dict[str, object]] = [
        {"id": "m1", "score": 0.42, "text": "Old Slack chatter about lunch."},
        {"id": "m2", "score": 0.95, "text": "Runbook: HTTP 429 means enable exponential backoff."},
        {"id": "m3", "score": 0.81, "text": "Gateway burst cap is 120 requests per minute."},
    ]

    packed = select_memories_within_budget(candidate_memories, max_tokens=26)
    packed_ids = [m["id"] for m in packed]  # List comprehension extracts IDs cleanly
    print("Selected memory IDs within 26-token budget:", packed_ids)
    # `json.dumps(..., indent=2)` ("dump string") formats a Python object as pretty JSON text
    print("Formatted context JSON:\n" + json.dumps(packed, indent=2))

    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_sandbox(candidate_memories)


if __name__ == "__main__":
    main()
