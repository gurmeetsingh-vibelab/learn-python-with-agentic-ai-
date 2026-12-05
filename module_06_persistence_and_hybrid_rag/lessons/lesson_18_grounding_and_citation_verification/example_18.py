r"""Lesson 18 Example: Regex & Set Verification -> Anti-Hallucination Citation Gate.

WHAT WE ARE BUILDING:
- Part A: A pre-compiled regex (`CITATION_RE`) using raw strings `r"..."`,
  escaped brackets `\[`/`\]`, and a capture group `(...)` to extract citation
  IDs, paired with set difference `-` to spot unknown tags.
- Part B: A 3-gate deterministic Citation Verifier (`verify_grounded_answer`)
  that blocks uncited claims, fabricated `[doc_99]` IDs, and ungrounded answers
  whose content words don't overlap with the cited chunks.

WHY IT MATTERS:
- Even with real retrieved chunks in the prompt, LLMs can omit citations,
  invent plausible-looking IDs (`[doc_99]`), or attach a real ID to an unrelated claim.
- A deterministic Python verifier gate runs in microseconds with zero extra
  LLM tokens and blocks hallucinations before they reach users.

HOW IT WORKS:
1. `re.compile(r"\[([a-zA-Z0-9_]+)\]")` compiles the citation pattern once.
2. Gate 1 checks `if not cited:` to reject answers with zero citations.
3. Gate 2 computes `set(cited) - set(retrieved_chunks.keys())` to catch
   fabricated IDs not present in the retrieved evidence.
4. Gate 3 extracts 4+ char words (`{4,}`) from cited chunks and the answer
   (minus `set(cited)`) and requires `len(answer_words & cited_words) >= 2`.

Run this file:
    python module_06_persistence_and_hybrid_rag/lessons/lesson_18_grounding_and_citation_verification/example_18.py
"""

import re  # Python's built-in regular expression module for pattern matching


# `UPPER_SNAKE_CASE` marks a module-level constant.
# - `r"..."` is a raw string so backslashes (`\[`, `\]`) pass straight to the regex engine.
# - `\[` and `\]` match literal square brackets (unescaped `[...]` defines a character class).
# - `(...)` is a capture group so `.findall()` returns just the inner ID (e.g., `"doc_1"`).
# - `[a-zA-Z0-9_]+` matches one or more letters, digits, or underscores.
CITATION_RE = re.compile(r"\[([a-zA-Z0-9_]+)\]")


def extract_citations(text: str) -> list[str]:
    """Return every citation ID inside `[...]` in `text` (preserving duplicates here)."""
    return CITATION_RE.findall(text)


def verify_grounded_answer(answer: str, retrieved_chunks: dict[str, str]) -> tuple[bool, str]:
    """Verify `answer` has valid citations and shares grounding terms with cited chunks.

    Returns `(is_verified, verdict_message)` (`tuple[bool, str]`).
    """
    # Gate 1: Reject answers that make claims with zero citations
    cited = extract_citations(answer)
    if not cited:
        return (False, "REJECTED: Answer contains no citations.")

    # Gate 2: Reject fabricated IDs using set subtraction `set(cited) - set(retrieved_chunks.keys())`
    # `sorted(...)` turns the unordered set into a deterministic list for clean logs.
    invalid = sorted(set(cited) - set(retrieved_chunks.keys()))
    if invalid:
        return (False, f"REJECTED: Fabricated citation IDs {invalid}.")

    # Gate 3: Check lightweight lexical grounding against the cited chunk text.
    # Join all cited chunks into one lowercase string (each unique ID read once via `set(cited)`).
    cited_text = " ".join(retrieved_chunks[cid].lower() for cid in set(cited))
    # `{4,}` matches words of 4+ chars, filtering out tiny stop words like "are", "of", "in".
    cited_words = set(re.findall(r"[a-z0-9_]{4,}", cited_text))
    # Subtract `set(cited)` so a citation ID like `doc_1` doesn't count as a content word!
    answer_words = set(re.findall(r"[a-z0-9_]{4,}", answer.lower())) - set(cited)
    # `&` computes set intersection: words present in BOTH the answer and cited chunks
    overlap = answer_words & cited_words
    if len(overlap) < 2:
        return (False, "REJECTED: Answer is not grounded in cited chunk evidence.")

    return (True, f"VERIFIED (citations={sorted(set(cited))}, shared_terms={len(overlap)})")


def main() -> None:
    """Run Part A (regex + set difference) and Part B (citation verifier gate)."""
    # ------------------------------------------------------------------
    # PART A: Simple Regex & Set Basics
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE REGEX & SET BASICS ===")
    sample = "Enable retries [doc_1] and verify limits [doc_99]."
    found = extract_citations(sample)
    print("Extracted tags:", found)
    # Set difference `-` finds tags in `found` that are NOT in `{"doc_1", "doc_2"}`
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
        "Refunds up to $100 are auto-approved within 14 days [doc_1].",  # Valid + grounded
        "Refunds are always approved immediately.",                      # Missing citations
        "According to policy [doc_99], refunds take 90 days.",           # Fabricated [doc_99]
        "Bananas grow in tropical climates [doc_1].",                    # Valid ID, ungrounded claim!
    ]

    for draft in candidates:
        # Unpack `(bool, str)` tuple returned by `verify_grounded_answer`
        ok, verdict = verify_grounded_answer(draft, chunks)
        print(f"Draft: {draft}\n  -> {verdict}")


if __name__ == "__main__":
    main()
