# Lesson 67 Solution: Grounding & Citation Verification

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
    seen: set[str] = set()
    ordered: list[str] = []
    for cid in CITATION_RE.findall(text):
        if cid not in seen:
            seen.add(cid)
            ordered.append(cid)
    return ordered


def _terms(text: str) -> set[str]:
    cleaned = CITATION_RE.sub("", text).lower()
    return {tok for tok in WORD_RE.findall(cleaned) if tok not in STOP_WORDS}


def _numbers(text: str) -> set[str]:
    cleaned = CITATION_RE.sub("", text).lower()
    return set(re.findall(r"\$?\d+", cleaned))


# --- Task 2: Check whether one claim sentence is supported by source text ---
def is_claim_supported(claim: str, source_text: str, min_overlap: float = 0.5) -> bool:
    """Return True if all numbers in `claim` appear in `source_text` and term overlap >= min_overlap."""
    claim_nums = _numbers(claim)
    if not claim_nums.issubset(_numbers(source_text)):
        return False
    claim_terms = _terms(claim)
    if not claim_terms:
        return False
    overlap = len(claim_terms & _terms(source_text)) / len(claim_terms)
    return overlap >= min_overlap


# --- Task 3: Guard a draft answer and return SAFE_REFUSAL if ungrounded ---
def guard_answer(draft: str, sources: dict[str, str], min_overlap: float = 0.5) -> tuple[str, float]:
    """Verify citations and claims per sentence; return (final_answer, faithfulness)."""
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", draft.strip()) if s.strip()]
    if not sentences:
        return (SAFE_REFUSAL, 0.0)

    supported = 0
    for sentence in sentences:
        cids = CITATION_RE.findall(sentence)
        if not cids or any(cid not in sources for cid in cids):
            continue
        combined = " ".join(sources[cid] for cid in cids)
        if is_claim_supported(sentence, combined, min_overlap=min_overlap):
            supported += 1

    faithfulness = supported / len(sentences)
    if faithfulness < 1.0:
        return (SAFE_REFUSAL, faithfulness)
    return (draft, faithfulness)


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
