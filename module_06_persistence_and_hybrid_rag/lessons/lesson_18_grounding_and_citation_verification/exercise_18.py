r"""Lesson 18 Exercise: Citation Extractor & Fabricated-Citation Guard.

WHAT WE ARE BUILDING:
- `extract_citations`: Extracts `[chunk_id]` tags from text and removes duplicates
  while preserving first-seen order.
- `verify_citations`: A deterministic gate returning `(bool, str)` that rejects
  answers with no citations or any fabricated ID not in `retrieved_ids`.

WHY IT MATTERS:
- `list(set(matches))` scrambles citation order, and `{}` creates a `dict` instead
  of a `set`. Mastering `set()` + `ordered` list deduplication and set difference
  (`-`) is essential for reliable citation pipelines.

HOW IT WORKS:
1. `extract_citations` uses `re.findall(r"\[([a-zA-Z0-9_]+)\]", text)` (raw string,
   escaped brackets, capture group) and deduplicates via `seen: set[str] = set()`.
2. `verify_citations` calls `extract_citations(answer)`, checks `if not cited:`,
   and computes `unknown = set(cited) - retrieved_ids` to catch fabricated IDs.

How to solve:
1. Replace `raise NotImplementedError(...)` in `extract_citations` and
   `verify_citations` with your implementation.
2. Run this file to verify against the built-in `assert` checks:
       python module_06_persistence_and_hybrid_rag/lessons/lesson_18_grounding_and_citation_verification/exercise_18.py
"""

import re  # Built-in regular expression module


def extract_citations(text: str) -> list[str]:
    """Extract unique citation IDs like `[doc_1]` in order of first appearance.

    Worked Examples:
    - `"See [doc_2], [doc_1], and again [doc_2]."` -> `["doc_2", "doc_1"]`
    - `"No tags here."`                            -> `[]`

    Step-by-step hints:
    1. Use `re.findall(r"\\[([a-zA-Z0-9_]+)\\]", text)` (raw string `r"..."` with
       escaped `\\[` / `\\]` and capture group `(...)` for the inner ID).
    2. Initialize `seen: set[str] = set()` (never `{}`!) and `ordered: list[str] = []`.
    3. Loop over matches: if `cid not in seen`, add to `seen` and append to `ordered`.
    4. Return `ordered` (`list(set(matches))` would scramble the order!).
    """
    # TODO: Implement extract_citations
    raise NotImplementedError("Implement extract_citations()")


def verify_citations(answer: str, retrieved_ids: set[str]) -> tuple[bool, str]:
    """Validate that `answer` cites at least one source and NO unknown IDs.

    Worked Examples:
    - `verify_citations("14-day refunds [doc_1].", {"doc_1", "doc_2"})` -> `(True, "OK")`
    - `verify_citations("14-day refunds.", {"doc_1"})`                  -> `(False, "Missing citations")`
    - `verify_citations("See [doc_9] and [doc_1].", {"doc_1"})`        -> `(False, "Fabricated citations: ['doc_9']")`

    Rules & Step-by-step hints:
    1. Call `cited = extract_citations(answer)`.
    2. If `not cited`: return `(False, "Missing citations")`.
    3. Compute `unknown = set(cited) - retrieved_ids`.
    4. If `unknown`: return `(False, f"Fabricated citations: {sorted(unknown)}")`.
    5. Otherwise return `(True, "OK")`.
    """
    # TODO: Implement verify_citations
    raise NotImplementedError("Implement verify_citations()")


def run_checks() -> None:
    """Self-test checks: `assert` verifies extraction order, empty cases, and gate rules."""
    assert extract_citations("See [doc_2], [doc_1], and again [doc_2].") == ["doc_2", "doc_1"], (
        "Must deduplicate while keeping first-seen order"
    )
    assert extract_citations("No tags here.") == [], "Text without tags must return []"

    ok1, msg1 = verify_citations("Policy allows 14-day refunds [doc_1].", {"doc_1", "doc_2"})
    assert (ok1, msg1) == (True, "OK"), "Valid cited ID must pass verification"

    ok2, msg2 = verify_citations("Policy allows refunds.", {"doc_1"})
    assert ok2 is False and "Missing" in msg2, "Uncited answer must be rejected as Missing"

    ok3, msg3 = verify_citations("See [doc_9] and [doc_1].", {"doc_1"})
    assert ok3 is False and "doc_9" in msg3, "Unknown tag [doc_9] must be flagged as fabricated"
    print("All Lesson 18 checks passed!")


if __name__ == "__main__":
    run_checks()
