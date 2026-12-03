"""Lesson 05 Example: Dicts & Sets -> Dynamic Tool Registry & RBAC Enforcement.

Run this file:
    python module_02_data_structures_and_tool_memory/lessons/lesson_05_dicts_sets_and_tool_registries/example_05.py
"""

from typing import Callable


def tool_search_kb(query: str) -> str:
    """Search internal knowledge base articles."""
    return f"KB match for '{query}': Restart worker pool on 503 spikes."


def tool_restart_worker(service: str) -> str:
    """Restart a production service worker (high-risk action)."""
    return f"Restarted worker for '{service}'."


def dispatch_tool(
    tool_name: str,
    argument: str,
    registry: dict[str, Callable[[str], str]],
    allowed_tools: set[str],
    seen_calls: set[tuple[str, str]],
) -> str:
    """Safely dispatch a tool call with RBAC and duplicate-call checks."""
    # Gate 1: Reject unknown / hallucinated tool names
    if tool_name not in registry:
        return f"ERROR: Unknown tool '{tool_name}'"

    # Gate 2: Enforce role-based permissions using set membership
    if tool_name not in allowed_tools:
        return f"DENIED: Role lacks permission for '{tool_name}'"

    # Gate 3: Prevent repeating identical tool calls
    call_signature = (tool_name, argument)
    if call_signature in seen_calls:
        return f"SKIPPED: Duplicate call {call_signature} already executed"

    seen_calls.add(call_signature)
    tool_fn = registry[tool_name]  # Look up the Python function stored in the dict
    return tool_fn(argument)


def main() -> None:
    # ------------------------------------------------------------------
    # PART A: Simple Python Basics (Dict lookups & Set deduplication)
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE DICT & SET BASICS ===")
    menu_prices = {"coffee": 3.50, "tea": 2.50}
    print("Coffee price:", menu_prices["coffee"])
    print("Juice price (safe .get):", menu_prices.get("juice", "Not on menu"))

    raw_tags = ["python", "agents", "python", "rag"]
    unique_tags = set(raw_tags)  # Automatically removes duplicates
    print("Unique tags:", sorted(unique_tags))
    print("Missing permissions:", {"read", "write"} - {"read"}, "\n")

    # ------------------------------------------------------------------
    # PART B: Dynamic Tool Registry, RBAC Set & Loop Deduplication
    # ------------------------------------------------------------------
    print("=== PART B: DYNAMIC TOOL REGISTRY & RBAC ===")
    # Notice we store function objects WITHOUT parentheses ()
    registry: dict[str, Callable[[str], str]] = {
        "search_kb": tool_search_kb,
        "restart_worker": tool_restart_worker,
    }
    viewer_permissions = {"search_kb"}
    seen_calls: set[tuple[str, str]] = set()  # Empty set MUST use set(), not {}

    test_calls = [
        ("search_kb", "503 spikes"),
        ("search_kb", "503 spikes"),        # duplicate
        ("restart_worker", "billing-api"),  # unauthorized for viewer
        ("drop_database", "prod"),          # hallucinated tool
    ]

    for name, arg in test_calls:
        result = dispatch_tool(name, arg, registry, viewer_permissions, seen_calls)
        print(f"Call ({name}, {arg!r}) -> {result}")


if __name__ == "__main__":
    main()
