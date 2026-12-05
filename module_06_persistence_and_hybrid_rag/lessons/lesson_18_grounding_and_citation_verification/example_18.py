r"""Lesson 18 Example: Regex & Set Verification -> Anti-Hallucination Citation Gate.

THE BIG PICTURE:
- This lesson is Step 3 of 3 in building the Hybrid RAG Copilot
  (`project_hybrid_rag_copilot`):
    Step 1 (Lesson 16): Durable SQLite persistence for sessions & checkpoints.
    Step 2 (Lesson 17): Overlapping chunking + Hybrid RAG (Keyword + Vector + RRF).
    Step 3 (Lesson 18): Deterministic citation & grounding verification gate.

THE PROBLEM WE ARE SOLVING:
- Even with real retrieved chunks in the prompt, LLMs can omit citations,
  invent plausible-looking IDs (`[doc_99]`), or attach a real ID to an
  unrelated claim.
- A deterministic Python verifier gate runs in microseconds with zero extra
  LLM tokens and blocks hallucinations before they reach users.

HOW IT WORKS:
- Part A: Uses a pre-compiled regex (`CITATION_RE`) and set difference (`-`) on
  a copilot draft answer to spot fabricated `[doc_99]` tags.
- Part B: Runs a 3-gate `verify_grounded_answer(answer, retrieved_chunks)` that
  rejects uncited claims, fabricated IDs, and ungrounded claims.

Run this file:
    python module_06_persistence_and_hybrid_rag/lessons/lesson_18_grounding_and_citation_verification/example_18.py
    python module_06_persistence_and_hybrid_rag/lessons/lesson_18_grounding_and_citation_verification/example_18.py --no-interactive
"""

import re   # Python's built-in regular expression module for pattern matching
import sys  # Used to check `sys.stdin.isatty()` and CLI flags like `--no-interactive`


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
    """Verify `answer` has valid citations and shares grounding terms with cited chunks."""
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


def interactive_sandbox(chunks: dict[str, str]) -> None:
    """Let the learner test draft answers against the 3-gate Citation Verifier."""
    print("\n--- Interactive Citation Verifier Sandbox (Enter for default, 'q' to quit) ---")
    print("Available chunks:", list(chunks.keys()))
    default_draft = "Refunds up to $100 are auto-approved within 14 days [doc_1]."
    while True:
        try:
            draft = input(f"Draft answer [{default_draft}] (or 'q'): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting interactive sandbox.")
            break
        if draft.lower() == "q":
            break
        draft = draft or default_draft
        ok, verdict = verify_grounded_answer(draft, chunks)
        print(f"  -> ok={ok} | {verdict}")


def main() -> None:
    """Run Part A (regex + set difference) and Part B (citation verifier gate)."""
    # ------------------------------------------------------------------
    # PART A: Copilot Citation Extraction & Set Difference
    # ------------------------------------------------------------------
    print("=== PART A: REGEX & SET BASICS (COPILOT CITATION AUDIT) ===")
    retrieved_ids = {"doc_1", "doc_2"}
    draft_snippet = "Scale checkout workers [doc_1] and verify limits [doc_99]."
    found = extract_citations(draft_snippet)
    print("Extracted tags:", found)
    # Set difference `-` finds tags in `found` that are NOT in `retrieved_ids`
    print("Unknown tags  :", set(found) - retrieved_ids, "\n")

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

    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_sandbox(chunks)


if __name__ == "__main__":
    main()
