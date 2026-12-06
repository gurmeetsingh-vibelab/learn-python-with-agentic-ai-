"""Lesson 05 Example: Dicts, Sets & Set Methods -> Dynamic Tool Registry & RBAC.

THE BIG PICTURE:
This lesson is Step 2 of 3 in building the Module 02 Memory & Tool Dispatcher project
(`project_memory_and_tool_dispatcher`). After setting up working memory and audit logs
(Lesson 04), the agent needs a safe way to look up tools (`dict`), manage and compare
role permissions (`set` & set methods), and block duplicate tool loops (`set` of `tuple`s).

THE PROBLEM WE ARE SOLVING:
1. Hardcoding `if/elif` chains for every tool doesn't scale. Storing first-class functions
   in a `dict` lets you add tools without changing the dispatcher.
2. Role permissions, capability checks, and duplicate-call guards require fast O(1) uniqueness
   and group comparisons—which is exactly what Python `set`s and their methods provide.

HOW IT WORKS:
1. Part A demonstrates `dict` lookups (`.get()`, `.items()`) and `set` creation/methods:
   `.add()`, `.update()`, `.discard()` vs `.remove()`, `|` (union), `&` (intersection),
   `-` (difference), `^` (symmetric difference), `.issubset()`, and `.isdisjoint()`.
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


def tool_read_logs(service: str) -> str:
    """Read recent error logs for a service (safe read-only action)."""
    return f"Logs for '{service}': 2 timeouts in last 5m."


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


def demo_dict_and_set_methods() -> set[str]:
    """Part A: Demonstrate dict lookups plus core set creation, mutation, and math methods."""
    print("=== PART A1: DICT BASICS (TOOL METADATA) ===")
    tool_docs = {
        "search_kb": "Look up incident runbooks",
        "read_logs": "Inspect recent service logs",
        "restart_worker": "Restart a production service worker",
    }
    print("search_kb doc:", tool_docs["search_kb"])
    # `.get(key, fallback)` safely returns the fallback instead of crashing with KeyError
    print("drop_db doc (safe .get):", tool_docs.get("drop_db", "Unknown tool"))
    for name, summary in tool_docs.items():   # `.items()` unpacks (key, value) pairs
        print(f"  * {name}: {summary}")

    print("\n=== PART A2: SET CREATION & MODIFICATION METHODS ===")
    # A `set` stores UNIQUE, UNORDERED, HASHABLE items. Empty set MUST be `set()`, never `{}`!
    requested_list = ["search_kb", "restart_worker", "search_kb", "read_logs"]
    unique_requested = set(requested_list)    # `set(...)` removes duplicates automatically
    print("Deduplicated via set():", sorted(unique_requested))

    # `.add(x)` inserts 1 item; `.update(iterable)` inserts multiple items at once
    viewer_permissions = {"search_kb"}
    viewer_permissions.add("read_logs")
    viewer_permissions.update(["search_kb", "deprecated_ping"])  # "search_kb" is not duplicated!

    # `.discard(x)` removes x safely (does NOTHING if missing), whereas `.remove(x)` raises KeyError
    viewer_permissions.discard("deprecated_ping")
    viewer_permissions.discard("never_existed")  # Safe! No KeyError
    print("Viewer permissions after .add/.update/.discard:", sorted(viewer_permissions))

    print("\n=== PART A3: SET MATH & RELATIONSHIP CHECKS ===")
    admin_only = {"restart_worker", "rotate_keys"}
    workflow_needs = {"search_kb", "read_logs"}

    print("Union (|):            ", sorted(viewer_permissions | admin_only))       # All combined
    print("Intersection (&):     ", sorted(unique_requested & viewer_permissions)) # Allowed requests
    print("Difference (-):       ", sorted(unique_requested - viewer_permissions)) # Blocked requests
    print("Symmetric Diff (^):   ", sorted(unique_requested ^ viewer_permissions)) # In one set only
    print("Workflow subset (<=)? ", workflow_needs.issubset(viewer_permissions))    # True
    print("Disjoint w/ admin?    ", viewer_permissions.isdisjoint(admin_only), "\n")  # True

    return viewer_permissions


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
    """Entry point demonstrating dict/set methods and dynamic tool dispatching."""
    viewer_permissions = demo_dict_and_set_methods()

    # ------------------------------------------------------------------
    # PART B: Dynamic Tool Registry, RBAC Set & Loop Deduplication
    # ------------------------------------------------------------------
    print("=== PART B: DYNAMIC TOOL REGISTRY & RBAC ===")
    # Store function objects WITHOUT `()` so they only run when dispatched later
    registry: dict[str, Callable[[str], str]] = {
        "search_kb": tool_search_kb,
        "read_logs": tool_read_logs,
        "restart_worker": tool_restart_worker,
    }
    seen_calls: set[tuple[str, str]] = set()  # Empty set MUST use `set()`, NOT `{}` (which is a dict!)

    test_calls = [
        ("search_kb", "503 spikes"),
        ("search_kb", "503 spikes"),        # duplicate call -> blocked by Gate 3
        ("read_logs", "billing-api"),       # allowed read-only call
        ("restart_worker", "billing-api"),  # unauthorized for viewer -> blocked by Gate 2
        ("drop_database", "prod"),          # hallucinated tool -> blocked by Gate 1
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
