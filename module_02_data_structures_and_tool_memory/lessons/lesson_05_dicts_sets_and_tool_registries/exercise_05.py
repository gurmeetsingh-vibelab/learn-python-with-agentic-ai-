"""Lesson 05 Exercise: Tool Registry & Deduplicating Research Frontier.

WHAT YOU ARE BUILDING:
Two security and deduplication utilities used in agent runtimes:
1. `find_unauthorized_tools(...)`: compares requested tools against allowed tools using
   set difference (`set_a - set_b`).
2. `filter_unvisited_urls(...)`: filters out duplicate/already-visited URLs in a research
   frontier while preserving original discovery order and updating `visited_urls` in place.

WHY IT MATTERS:
Agents need instant O(1) permission checks to block unauthorized tool calls, and
order-preserving URL deduplication so web-research agents don't scrape the same page twice.

HOW THE TESTS WORK:
`run_checks()` uses `assert` statements to verify both the returned values AND that
`visited_urls` was updated in place.

HOW TO SOLVE:
1. Replace `raise NotImplementedError(...)` inside `find_unauthorized_tools` and
   `filter_unvisited_urls` with your implementation.
2. Run this file until you see `All Lesson 05 checks passed!`:
       python module_02_data_structures_and_tool_memory/lessons/lesson_05_dicts_sets_and_tool_registries/exercise_05.py
"""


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
    assert find_unauthorized_tools(["read", "write", "delete"], {"read", "search"}) == {"write", "delete"}
    assert find_unauthorized_tools(["read"], {"read"}) == set()

    visited = {"https://docs.python.org"}
    batch_1 = filter_unvisited_urls(
        ["https://docs.python.org", "https://a.dev", "https://a.dev", "https://b.dev"],
        visited,
    )
    assert batch_1 == ["https://a.dev", "https://b.dev"]
    assert visited == {"https://docs.python.org", "https://a.dev", "https://b.dev"}
    print("All Lesson 05 checks passed!")


if __name__ == "__main__":
    run_checks()
