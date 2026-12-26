# Lesson 64 Solution: Keyword Search (TF-IDF & BM25)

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
    tokens = TOKEN_RE.findall(text.lower())
    if drop_stop_words:
        return [tok for tok in tokens if tok not in STOP_WORDS]
    return tokens


# --- Task 2: Compute smoothed IDF scores across tokenized documents ---
def compute_idf(tokenized_docs: list[list[str]]) -> dict[str, float]:
    """Return {term: math.log(1 + (N - df + 0.5) / (df + 0.5))} for every term."""
    num_docs = len(tokenized_docs)
    if num_docs == 0:
        return {}

    df: Counter[str] = Counter()
    for tokens in tokenized_docs:
        for term in set(tokens):
            df[term] += 1

    return {
        term: math.log(1.0 + (num_docs - freq + 0.5) / (freq + 0.5))
        for term, freq in df.items()
    }


# --- Task 3: Rank documents with simplified BM25 ---
def bm25_rank(
    query: str,
    docs: list[str],
    top_k: int = 2,
    k1: float = 1.5,
    b: float = 0.75,
) -> list[tuple[int, float]]:
    """Return top-k (doc_index, score) pairs with score > 0 sorted descending."""
    if not docs or top_k <= 0:
        return []

    tokenized_docs = [tokenize(doc) for doc in docs]
    doc_lengths = [len(tokens) for tokens in tokenized_docs]
    avg_dl = sum(doc_lengths) / len(doc_lengths)
    if avg_dl == 0.0:
        return []

    term_freqs = [Counter(tokens) for tokens in tokenized_docs]
    idf = compute_idf(tokenized_docs)
    query_terms = tokenize(query)

    results: list[tuple[int, float]] = []
    for idx, tf_map in enumerate(term_freqs):
        score = 0.0
        dl = doc_lengths[idx]
        for term in query_terms:
            tf = tf_map.get(term, 0)
            if tf == 0:
                continue
            denom = tf + k1 * (1.0 - b + b * (dl / avg_dl))
            score += idf.get(term, 0.0) * ((tf * (k1 + 1.0)) / denom)
        if score > 0.0:
            results.append((idx, score))

    results.sort(key=lambda pair: pair[1], reverse=True)
    return results[:top_k]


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
