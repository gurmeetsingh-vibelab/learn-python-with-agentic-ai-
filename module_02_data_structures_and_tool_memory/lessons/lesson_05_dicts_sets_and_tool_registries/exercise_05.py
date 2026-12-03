"""Lesson 05 Exercise: Tool Registry & Deduplicating Research Frontier.

Goal:
Practice converting lists to sets, computing set difference (`set_a - set_b`),
and using a `set` to keep track of items already seen while preserving order.

How to solve:
1. Complete `find_unauthorized_tools` and `filter_unvisited_urls`.
2. Run this file to verify:
       python module_02_data_structures_and_tool_memory/lessons/lesson_05_dicts_sets_and_tool_registries/exercise_05.py
"""


def find_unauthorized_tools(requested_tools: list[str], allowed_tools: set[str]) -> set[str]:
    """Return a set of tools from `requested_tools` that are NOT in `allowed_tools`.

    Hint: `set(requested_tools) - allowed_tools` returns every requested tool
    missing from `allowed_tools`.
    """
    # TODO: Implement using set difference or a set comprehension
    raise NotImplementedError("Implement find_unauthorized_tools()")


def filter_unvisited_urls(candidate_urls: list[str], visited_urls: set[str]) -> list[str]:
    """Return a list of new URLs in their original order, skipping already-visited or duplicate URLs.

    Step-by-step hints:
    1. Create `new_urls: list[str] = []`.
    2. Loop `for url in candidate_urls:`.
    3. If `url not in visited_urls`:
       - `new_urls.append(url)`
       - `visited_urls.add(url)`  (so duplicates later in `candidate_urls` are also skipped!)
    4. Return `new_urls`.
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
