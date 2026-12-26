# Lesson 64 Exercise: Keyword Search (TF-IDF & BM25)
# Complete each # TODO section using regex tokenization, Counter, and math.log.
# Run this file until every check at the bottom prints [PASS]!

from __future__ import annotations

from collections import Counter
import math
import re

STOP_WORDS: frozenset[str] = frozenset(
    {"a", "an", "and", "are", "for", "in", "is", "of", "on", "the", "to", "with"}
)
TOKEN_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


# --- Task 1: Tokenize text while preserving hyphenated codes ---
def tokenize(text: str, drop_stop_words: bool = True) -> list[str]:
    """Lowercase text, extract words/codes with TOKEN_RE, and optionally drop stop words."""
    # TODO: Use TOKEN_RE.findall(text.lower()) and filter STOP_WORDS when drop_stop_words is True
    return []


# --- Task 2: Compute smoothed IDF scores across tokenized documents ---
def compute_idf(tokenized_docs: list[list[str]]) -> dict[str, float]:
    """Return {term: math.log(1 + (N - df + 0.5) / (df + 0.5))} for every term."""
    # TODO: Count document frequency (use set(tokens) per doc!) and apply the IDF formula
    return {}


# --- Task 3: Rank documents with simplified BM25 ---
def bm25_rank(
    query: str,
    docs: list[str],
    top_k: int = 2,
    k1: float = 1.5,
    b: float = 0.75,
) -> list[tuple[int, float]]:
    """Return top-k (doc_index, score) pairs with score > 0 sorted descending."""
    # TODO: Tokenize docs, build term freqs & doc lengths, compute IDF, score query terms
    return []


# ================= CHECKS (do not edit below) =================
def _run_checks() -> None:
    print("=== Lesson 64 Exercise Checks ===")

    toks = tokenize("The Error E503-AUTH is on the auth-gateway service!")
    if toks == ["error", "e503-auth", "auth-gateway", "service"]:
        print("[PASS] Task 1: tokenize kept hyphenated codes and dropped stop words.")
    elif not toks:
        print("[TODO] Task 1: tokenize returned an empty list.")
    else:
        print(f"[FAIL] Task 1: got toks={toks!r}.")

    sample = [
        ["e503-auth", "service", "timeout"],
        ["e504-bill", "service", "retry"],
        ["pol-104", "refund", "service"],
    ]
    idf = compute_idf(sample)
    if not idf:
        print("[TODO] Task 2: compute_idf returned an empty dict.")
    elif idf.get("e503-auth", 0.0) > idf.get("service", 0.0) > 0.0 and len(idf) == 7:
        print("[PASS] Task 2: rare terms receive higher IDF than common terms.")
    else:
        print(f"[FAIL] Task 2: unexpected idf={idf!r}.")

    corpus = [
        "Error E503-AUTH: auth-gateway failed to verify session token.",
        "Policy POL-104 covers refund approvals above $500.",
        "Billing service returned E504-BILL during nightly invoice run.",
    ]
    ranked = bm25_rank("E503-AUTH", corpus, top_k=2)
    if not ranked:
        print("[TODO] Task 3: bm25_rank returned an empty list.")
    elif ranked[0][0] == 0 and ranked[0][1] > 0.0 and len(ranked) == 1:
        print("[PASS] Task 3: bm25_rank found exact error-code match first and dropped zero scores.")
    else:
        print(f"[FAIL] Task 3: got ranked={ranked!r}.")


if __name__ == "__main__":
    _run_checks()
