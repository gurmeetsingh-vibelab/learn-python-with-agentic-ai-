# Lesson 67 Exercise: Grounding & Citation Verification
# Complete each # TODO section using `re`, capture groups, and grounding checks.
# Run this file until every check at the bottom prints [PASS]!

from __future__ import annotations

import re

CITATION_RE = re.compile(r"\[([A-Z0-9-]+(?:#c\d+)?)\]")
WORD_RE = re.compile(r"\$?\d+|[a-z]{3,}")
STOP_WORDS: frozenset[str] = frozenset(
    {"and", "are", "for", "from", "must", "not", "the", "this", "with", "within"}
)
SAFE_REFUSAL = "I cannot verify this answer from the retrieved documents."


# --- Task 1: Extract unique citation IDs in appearance order ---
def extract_citations(text: str) -> list[str]:
    """Use CITATION_RE.findall(text) and return unique IDs preserving first-seen order."""
    # TODO: Deduplicate matches from CITATION_RE.findall(text) while keeping order
    return []


# --- Task 2: Check whether one claim sentence is supported by source text ---
def is_claim_supported(claim: str, source_text: str, min_overlap: float = 0.5) -> bool:
    """Return True if all numbers in `claim` appear in `source_text` and term overlap >= min_overlap."""
    # TODO: Strip citations, extract numbers and content words (excluding STOP_WORDS), compare
    return False


# --- Task 3: Guard a draft answer and return SAFE_REFUSAL if ungrounded ---
def guard_answer(draft: str, sources: dict[str, str], min_overlap: float = 0.5) -> tuple[str, float]:
    """Verify citations and claims per sentence; return (final_answer, faithfulness).

    If any citation is missing from `sources` or faithfulness < 1.0, return (SAFE_REFUSAL, score).
    """
    # TODO: Split sentences, check citations exist in sources, reuse is_claim_supported
    return ("", 0.0)


# ================= CHECKS (do not edit below) =================
def _run_checks() -> None:
    print("=== Lesson 67 Exercise Checks ===")

    cids = extract_citations("See [POL-104#c0], [RB-AUTH], and again [POL-104#c0].")
    if cids == ["POL-104#c0", "RB-AUTH"]:
        print("[PASS] Task 1: extract_citations returned unique IDs in order.")
    elif not cids:
        print("[TODO] Task 1: extract_citations returned an empty list.")
    else:
        print(f"[FAIL] Task 1: got cids={cids!r}.")

    src = "Refunds of $500 or more require finance director approval within 2 days."
    good = is_claim_supported("Refunds of $500 require finance director approval [POL-104#c0].", src)
    bad_num = is_claim_supported("Refunds of $900 require finance director approval [POL-104#c0].", src)
    if good and not bad_num:
        print("[PASS] Task 2: is_claim_supported passed valid claim and caught altered dollar amount.")
    elif not good and not bad_num:
        print("[TODO] Task 2: is_claim_supported returned False for all inputs.")
    else:
        print(f"[FAIL] Task 2: good={good}, bad_num={bad_num}.")

    sources = {
        "POL-104#c0": src,
        "POL-301": "Report a stolen laptop to security to revoke access tokens.",
    }
    ok_draft = "Refunds of $500 require finance director approval [POL-104#c0]."
    bad_draft = "Refunds of $500 require finance director approval [POL-999]."
    ans_ok, score_ok = guard_answer(ok_draft, sources)
    ans_bad, score_bad = guard_answer(bad_draft, sources)
    if ans_ok == "" and ans_bad == "":
        print("[TODO] Task 3: guard_answer is not implemented yet.")
    elif ans_ok == ok_draft and score_ok == 1.0 and ans_bad == SAFE_REFUSAL and score_bad == 0.0:
        print("[PASS] Task 3: guard_answer allowed grounded draft and blocked hallucinated citation.")
    else:
        print(
            f"[FAIL] Task 3: ans_ok={ans_ok!r}, score_ok={score_ok}, "
            f"ans_bad={ans_bad!r}, score_bad={score_bad}."
        )


if __name__ == "__main__":
    _run_checks()
