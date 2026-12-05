"""Lesson 05 Example: Dicts & Sets -> Dynamic Tool Registry & RBAC Enforcement.

THE BIG PICTURE:
This lesson is Step 2 of 3 in building the Module 02 Memory & Tool Dispatcher project
(`project_memory_and_tool_dispatcher`). After setting up working memory and audit logs
(Lesson 04), the agent needs a safe way to look up tools (`dict`), enforce role
permissions (`set`), and block infinite duplicate tool loops (`set` of `tuple`s).

THE PROBLEM WE ARE SOLVING:
Hardcoding `if/elif` chains for every tool doesn't scale past a few tools. Storing
first-class functions in a `dict` lets you add tools without changing the dispatcher,
while `set` membership gives instant O(1) security and loop-deduplication checks.

HOW IT WORKS:
1. Part A demonstrates `dict` lookups (`.get()`), `set()` deduplication, `sorted()`,
   and set difference (`A - B`) using tool metadata and role permissions.
2. Part B stores function objects without `()` in `registry` and runs 3 safety gates
   before invoking `registry[tool_name](argument)`.
3. An interactive sandbox at the end lets you test tool calls against the 3 gates.

Run this file:
    python module_02_data_structures_and_tool_memory/lessons/lesson_05_dicts_sets_and_tool_registries/example_05.py
"""

import sys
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


def interactive_sandbox(
    registry: dict[str, Callable[[str], str]],
    allowed_tools: set[str],
    seen_calls: set[tuple[str, str]],
) -> None:
    """Let the learner dispatch tool calls interactively against the 3 safety gates."""
    print("\n=== INTERACTIVE SANDBOX: TOOL DISPATCHER ===")
    print(f"Registered tools: {sorted(registry)} | Allowed for viewer: {sorted(allowed_tools)}")
    print("Enter 'tool:argument' (e.g. 'search_kb:latency'), Enter for default, or 'q' to quit.")

    while True:
        try:
            raw = input("\ntool:argument [search_kb:latency] (or 'q'): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting sandbox.")
            break

        if raw.lower() == "q":
            print("Exiting sandbox.")
            break

        entry = "search_kb:latency" if raw == "" else raw
        if ":" not in entry:
            print("Format must be 'tool:argument' (e.g. 'restart_worker:auth-api').")
            continue

        name, arg = entry.split(":", 1)
        result = dispatch_tool(name.strip(), arg.strip(), registry, allowed_tools, seen_calls)
        print(f"Result -> {result}")
        print(f"Seen calls so far: {len(seen_calls)}")


def main() -> None:
    """Entry point demonstrating dict/set basics and dynamic tool dispatching."""
    # ------------------------------------------------------------------
    # PART A: Core Python Basics in the Tool-Dispatch Domain
    # ------------------------------------------------------------------
    print("=== PART A: DICT & SET BASICS (TOOL-DISPATCH DOMAIN) ===")
    tool_docs = {
        "search_kb": "Look up incident runbooks",
        "restart_worker": "Restart a production service worker",
    }
    print("search_kb doc:", tool_docs["search_kb"])
    # `.get(key, fallback)` safely returns the fallback instead of crashing with KeyError
    print("drop_db doc (safe .get):", tool_docs.get("drop_db", "Unknown tool"))

    requested_tools = ["search_kb", "restart_worker", "search_kb"]
    unique_requested = set(requested_tools)  # Converting list -> set erases duplicates automatically
    # Sets are unordered, so `sorted(...)` returns a clean alphabetical list
    print("Unique requested tools:", sorted(unique_requested))
    viewer_permissions = {"search_kb"}
    print("Blocked for viewer (set diff):", unique_requested - viewer_permissions, "\n")

    # ------------------------------------------------------------------
    # PART B: Dynamic Tool Registry, RBAC Set & Loop Deduplication
    # ------------------------------------------------------------------
    print("=== PART B: DYNAMIC TOOL REGISTRY & RBAC ===")
    # Store function objects WITHOUT `()` so they only run when dispatched later
    registry: dict[str, Callable[[str], str]] = {
        "search_kb": tool_search_kb,
        "restart_worker": tool_restart_worker,
    }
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

    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_sandbox(registry, viewer_permissions, seen_calls)


if __name__ == "__main__":
    main()
