"""Lesson 05 Exercise: Tool Registry & Deduplicating Research Frontier.

THE BIG PICTURE:
This exercise is Step 2 of 3 in the Module 02 Memory & Tool Dispatcher project
(`project_memory_and_tool_dispatcher`). Here you implement the O(1) `set` permission
checker and order-preserving deduplicator that protect an agent from unauthorized
tool calls and redundant work.

THE PROBLEM WE ARE SOLVING:
1. `find_unauthorized_tools(...)`: compares requested tools against allowed tools using
   set difference (`set_a - set_b`).
2. `filter_unvisited_urls(...)`: filters out duplicate/already-visited URLs in a research
   frontier while preserving original discovery order and updating `visited_urls` in place.

HOW THE TESTS WORK:
`run_checks()` prints `[PASS]` or `[FAIL]` for each assertion. If a stub still raises
`NotImplementedError`, it prints a `[TODO]` hint and exits with code 1. Once all checks
pass, a Live Scenario Demo and interactive playground run automatically.

HOW TO SOLVE:
1. Replace `raise NotImplementedError(...)` inside `find_unauthorized_tools` and
   `filter_unvisited_urls` with your implementation.
2. Run this file until you see `All Lesson 05 checks passed!`:
       python module_02_data_structures_and_tool_memory/lessons/lesson_05_dicts_sets_and_tool_registries/exercise_05.py
"""

import sys


def find_unauthorized_tools(requested_tools: list[str], allowed_tools: set[str]) -> set[str]:
    """Return a `set` of tools from `requested_tools` that are NOT in `allowed_tools`.

    Worked Example:
    - `requested_tools = ["read", "write", "delete"]`
    - `allowed_tools   = {"read", "search"}`
    - Convert `requested_tools` to a `set` (`{"read", "write", "delete"}`),
      then subtract `allowed_tools` -> returns `{"write", "delete"}`.

    Hint: `return set(requested_tools) - allowed_tools`
    """
    # TODO: Implement using set difference or a set comprehension
    raise NotImplementedError("Implement find_unauthorized_tools()")


def filter_unvisited_urls(candidate_urls: list[str], visited_urls: set[str]) -> list[str]:
    """Return new URLs in original order, skipping already-visited or duplicate URLs.

    Why use BOTH a `list` and a `set`?
    - `new_urls` (`list`) keeps the exact original discovery order.
    - `visited_urls` (`set`) gives fast O(1) lookup AND remembers URLs across future batches.

    Worked Example:
    - Start `visited = {"https://docs.python.org"}`
    - `candidate_urls = ["https://docs.python.org", "https://a.dev", "https://a.dev", "https://b.dev"]`
    - Output: `["https://a.dev", "https://b.dev"]` (second `"https://a.dev"` skipped!)
    - `visited` is updated in place to `{"https://docs.python.org", "https://a.dev", "https://b.dev"}`.

    Step-by-step hints:
    1. Create `new_urls: list[str] = []`.
    2. Loop `for url in candidate_urls:`.
    3. `if url not in visited_urls:`
       - `new_urls.append(url)`
       - `visited_urls.add(url)`  (Notice sets use `.add()`, lists use `.append()`!)
    4. `return new_urls`.
    """
    # TODO: Implement deduplicated URL frontier filtering
    raise NotImplementedError("Implement filter_unvisited_urls()")


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    try:
        assert find_unauthorized_tools(["read", "write", "delete"], {"read", "search"}) == {"write", "delete"}
        print("[PASS] find_unauthorized_tools() detects disallowed tools via set difference")
        assert find_unauthorized_tools(["read"], {"read"}) == set()
        print("[PASS] find_unauthorized_tools() returns empty set when all tools are allowed")

        visited = {"https://docs.python.org"}
        batch_1 = filter_unvisited_urls(
            ["https://docs.python.org", "https://a.dev", "https://a.dev", "https://b.dev"],
            visited,
        )
        assert batch_1 == ["https://a.dev", "https://b.dev"], f"Unexpected batch_1: {batch_1}"
        assert visited == {"https://docs.python.org", "https://a.dev", "https://b.dev"}
        print("[PASS] filter_unvisited_urls() preserves order and updates visited_urls in place")
    except NotImplementedError as err:
        print(f"[TODO] {err} — replace the TODO stub in exercise_05.py and re-run.")
        sys.exit(1)
    except AssertionError as err:
        print(f"[FAIL] {err}")
        sys.exit(1)

    print("All Lesson 05 checks passed!")


def run_live_demo() -> None:
    """Demonstrate the learner's functions in an agent RBAC + frontier scenario."""
    print("\n=== LIVE SCENARIO DEMO: RBAC & RESEARCH FRONTIER ===")
    blocked = find_unauthorized_tools(["search_runbook", "restart_service"], {"search_runbook"})
    print("Blocked tools for analyst:", sorted(blocked))

    visited: set[str] = {"https://status.example.com"}
    batch = filter_unvisited_urls(
        ["https://status.example.com", "https://runbook.local/429", "https://runbook.local/429"],
        visited,
    )
    print("New URLs to fetch:", batch)


def interactive_playground() -> None:
    """Interactive playground to test `filter_unvisited_urls()` across batches."""
    print("\n=== INTERACTIVE PLAYGROUND ===")
    visited: set[str] = {"https://docs.python.org"}
    print("Enter comma-separated URLs (Enter for default, 'q' to quit):")
    while True:
        try:
            raw = input("urls [https://a.dev, https://docs.python.org, https://b.dev]: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting playground.")
            break
        if raw.lower() == "q":
            break
        candidates = (
            ["https://a.dev", "https://docs.python.org", "https://b.dev"]
            if raw == ""
            else [u.strip() for u in raw.split(",") if u.strip()]
        )
        fresh = filter_unvisited_urls(candidates, visited)
        print("Accepted new URLs:", fresh)
        print("Total visited:", len(visited))


if __name__ == "__main__":
    run_checks()
    run_live_demo()
    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_playground()
