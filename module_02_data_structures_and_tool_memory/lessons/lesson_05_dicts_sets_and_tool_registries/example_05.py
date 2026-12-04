"""Lesson 05 Example: Dicts & Sets -> Dynamic Tool Registry & RBAC Enforcement.

What this script demonstrates:
- Part A: Dictionary lookups (`d[k]`, `d.get()`), `set()` deduplication, `sorted()`,
          and set difference (`set_a - set_b`).
- Part B: Storing Python functions inside a dictionary (`registry`) without `()`,
          enforcing RBAC permissions via a `set`, and deduplicating `(tool, arg)` tuples.

Run this file:
    python module_02_data_structures_and_tool_memory/lessons/lesson_05_dicts_sets_and_tool_registries/example_05.py
"""

# `Callable` lets us write a type hint for variables/values that are functions.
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
    # `dict[str, Callable[[str], str]]` = dict mapping string name -> function(str) -> str
    registry: dict[str, Callable[[str], str]],
    allowed_tools: set[str],
    # `set[tuple[str, str]]` = set of hashable 2-string tuples (lists cannot go inside a set!)
    seen_calls: set[tuple[str, str]],
) -> str:
    """Safely dispatch a tool call through 3 security & reliability gates."""
    # Gate 1: Reject unknown / hallucinated tool names before indexing `registry[tool_name]`
    if tool_name not in registry:
        return f"ERROR: Unknown tool '{tool_name}'"

    # Gate 2: Enforce role-based permissions using instant O(1) set membership
    if tool_name not in allowed_tools:
        return f"DENIED: Role lacks permission for '{tool_name}'"

    # Gate 3: Prevent repeating identical tool+argument calls in an agent loop
    call_signature = (tool_name, argument)
    if call_signature in seen_calls:
        return f"SKIPPED: Duplicate call {call_signature} already executed"

    seen_calls.add(call_signature)    # Sets use `.add()`, whereas lists use `.append()`
    tool_fn = registry[tool_name]     # Fetch the stored function object
    return tool_fn(argument)          # Now invoke it with `(argument)`!


def main() -> None:
    # ------------------------------------------------------------------
    # PART A: Simple Python Basics (Dict lookups & Set deduplication)
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE DICT & SET BASICS ===")
    menu_prices = {"coffee": 3.50, "tea": 2.50}
    print("Coffee price:", menu_prices["coffee"])
    # `.get(key, fallback)` safely returns the fallback instead of crashing with KeyError
    print("Juice price (safe .get):", menu_prices.get("juice", "Not on menu"))

    raw_tags = ["python", "agents", "python", "rag"]
    unique_tags = set(raw_tags)  # Converting list -> set erases duplicates automatically
    # Sets are unordered, so `sorted(unique_tags)` returns a clean alphabetical list
    print("Unique tags:", sorted(unique_tags))
    print("Missing permissions:", {"read", "write"} - {"read"}, "\n")

    # ------------------------------------------------------------------
    # PART B: Dynamic Tool Registry, RBAC Set & Loop Deduplication
    # ------------------------------------------------------------------
    print("=== PART B: DYNAMIC TOOL REGISTRY & RBAC ===")
    # Store function objects WITHOUT `()` so they only run when dispatched later
    registry: dict[str, Callable[[str], str]] = {
        "search_kb": tool_search_kb,
        "restart_worker": tool_restart_worker,
    }
    viewer_permissions = {"search_kb"}
    seen_calls: set[tuple[str, str]] = set()  # Empty set MUST use `set()`, NOT `{}` (which is a dict!)

    test_calls = [
        ("search_kb", "503 spikes"),
        ("search_kb", "503 spikes"),        # duplicate call
        ("restart_worker", "billing-api"),  # unauthorized for viewer role
        ("drop_database", "prod"),          # hallucinated tool
    ]

    # Tuple unpacking in `for`: splits each `(tool, arg)` pair into `name` and `arg`
    for name, arg in test_calls:
        result = dispatch_tool(name, arg, registry, viewer_permissions, seen_calls)
        # `{arg!r}` uses repr() formatting so string quotes appear around `'503 spikes'`
        print(f"Call ({name}, {arg!r}) -> {result}")


if __name__ == "__main__":
    main()
