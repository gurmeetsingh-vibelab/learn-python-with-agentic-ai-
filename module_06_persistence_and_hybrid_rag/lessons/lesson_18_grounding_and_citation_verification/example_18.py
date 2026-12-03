"""Lesson 18 Example: Regex & Set Verification -> Anti-Hallucination Citation Gate.

Run this file:
    python module_06_persistence_and_hybrid_rag/lessons/lesson_18_grounding_and_citation_verification/example_18.py
"""

import re


CITATION_RE = re.compile(r"\[([a-zA-Z0-9_]+)\]")


def extract_citations(text: str) -> list[str]:
    return CITATION_RE.findall(text)


def verify_grounded_answer(answer: str, retrieved_chunks: dict[str, str]) -> tuple[bool, str]:
    """Verify answer has valid citations and shares grounding terms with cited chunks."""
    cited = extract_citations(answer)
    if not cited:
        return (False, "REJECTED: Answer contains no citations.")

    invalid = sorted(set(cited) - set(retrieved_chunks.keys()))
    if invalid:
        return (False, f"REJECTED: Fabricated citation IDs {invalid}.")

    # Check lightweight lexical grounding against the cited chunk text
    cited_text = " ".join(retrieved_chunks[cid].lower() for cid in set(cited))
    cited_words = set(re.findall(r"[a-z0-9_]{4,}", cited_text))
    answer_words = set(re.findall(r"[a-z0-9_]{4,}", answer.lower())) - set(cited)
    overlap = answer_words & cited_words
    if len(overlap) < 2:
        return (False, "REJECTED: Answer is not grounded in cited chunk evidence.")

    return (True, f"VERIFIED (citations={sorted(set(cited))}, shared_terms={len(overlap)})")


def main() -> None:
    # ------------------------------------------------------------------
    # PART A: Simple Regex & Set Basics
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE REGEX & SET BASICS ===")
    sample = "Enable retries [doc_1] and verify limits [doc_99]."
    found = extract_citations(sample)
    print("Extracted tags:", found)
    print("Unknown tags  :", set(found) - {"doc_1", "doc_2"}, "\n")

    # ------------------------------------------------------------------
    # PART B: Anti-Hallucination Citation Verifier Gate
    # ------------------------------------------------------------------
    print("=== PART B: CITATION VERIFIER GATE ===")
    chunks = {
        "doc_1": "Refunds up to $100 are auto-approved within 14 days of purchase.",
        "doc_2": "Enterprise refunds above $100 require finance manager approval.",
    }

    candidates = [
        "Refunds up to $100 are auto-approved within 14 days [doc_1].",
        "Refunds are always approved immediately.",
        "According to policy [doc_99], refunds take 90 days.",
        "Bananas grow in tropical climates [doc_1].",
    ]

    for draft in candidates:
        ok, verdict = verify_grounded_answer(draft, chunks)
        print(f"Draft: {draft}\n  -> {verdict}")


if __name__ == "__main__":
    main()
