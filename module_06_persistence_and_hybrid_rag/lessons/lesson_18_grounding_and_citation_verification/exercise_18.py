"""Lesson 18 Exercise: Citation Extractor & Fabricated-Citation Guard.

Goal:
Practice regex extraction (`re.findall`), preserving unique order, and validating
extracted IDs against retrieved document IDs using sets.

How to solve:
1. Complete `extract_citations` and `verify_citations`.
2. Run this file to verify:
       python module_06_persistence_and_hybrid_rag/lessons/lesson_18_grounding_and_citation_verification/exercise_18.py
"""

import re


def extract_citations(text: str) -> list[str]:
    """Extract unique citation IDs like '[doc_1]' in order of first appearance.

    Step-by-step hints:
    1. Use `re.findall(r"\\[([a-zA-Z0-9_]+)\\]", text)`.
    2. Deduplicate while preserving order using a `seen: set[str] = set()` and result list.
    """
    # TODO: Implement extract_citations
    raise NotImplementedError("Implement extract_citations()")


def verify_citations(answer: str, retrieved_ids: set[str]) -> tuple[bool, str]:
    """Validate that `answer` cites at least one source and NO unknown IDs.

    Rules:
    - If no citations found -> return `(False, "Missing citations")`
    - If any citation is not in `retrieved_ids` -> return `(False, f"Fabricated citations: {sorted(unknown)}")`
    - Otherwise -> return `(True, "OK")`
    """
    # TODO: Implement verify_citations
    raise NotImplementedError("Implement verify_citations()")


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    assert extract_citations("See [doc_2], [doc_1], and again [doc_2].") == ["doc_2", "doc_1"]
    assert extract_citations("No tags here.") == []

    ok1, msg1 = verify_citations("Policy allows 14-day refunds [doc_1].", {"doc_1", "doc_2"})
    assert (ok1, msg1) == (True, "OK")

    ok2, msg2 = verify_citations("Policy allows refunds.", {"doc_1"})
    assert ok2 is False and "Missing" in msg2

    ok3, msg3 = verify_citations("See [doc_9] and [doc_1].", {"doc_1"})
    assert ok3 is False and "doc_9" in msg3
    print("All Lesson 18 checks passed!")


if __name__ == "__main__":
    run_checks()
