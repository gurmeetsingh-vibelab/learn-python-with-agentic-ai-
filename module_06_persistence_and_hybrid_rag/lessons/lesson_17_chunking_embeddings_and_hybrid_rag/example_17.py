"""Lesson 17 Example: Chunking & Cosine Similarity -> Hybrid RAG with RRF.

WHAT WE ARE BUILDING:
- Part A: A sliding-window word chunker (`chunk_text`) with overlap validation,
  plus a pure-Python `cosine_similarity()` function built with `zip()` and `math.sqrt()`.
- Part B: A complete Hybrid RAG retriever that runs exact keyword matching and
  bag-of-words cosine similarity in parallel, then merges their ranked lists
  using Reciprocal Rank Fusion (`reciprocal_rank_fusion`).

WHY IT MATTERS:
- Zero-overlap chunking slices facts in half at chunk boundaries.
- Vector-only search struggles with exact rare identifiers like `ERR_503`, while
  keyword-only search misses paraphrased concepts.
- Hybrid RAG + RRF combines both signals without fragile score-scaling hacks.

HOW IT WORKS:
1. `chunk_text` steps through `words` by `step = chunk_size - overlap`, slices
   `words[start : start + chunk_size]`, and breaks once the end is reached.
2. `tokenize` lowercases text and extracts `[a-z0-9_]+` tokens (keeping `err_503` intact).
3. `cosine_similarity` computes `dot / (norm_a * norm_b)` with a zero-norm guard.
4. `vocab` is built via set union `|` across all docs and the query so every
   vector shares the same coordinate space.
5. `reciprocal_rank_fusion` sums `1.0 / (k + rank)` with `enumerate(..., start=1)`.

Run this file:
    python module_06_persistence_and_hybrid_rag/lessons/lesson_17_chunking_embeddings_and_hybrid_rag/example_17.py
"""

import math  # Provides `math.sqrt()` to compute vector lengths (L2 norms)
import re    # Provides `re.findall()` for simple word/code tokenization


def chunk_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    """Split `text` into overlapping word chunks of at most `chunk_size` words."""
    # Guard against invalid sizes: if `overlap >= chunk_size`, `step <= 0` would stall!
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Require 0 <= overlap < chunk_size")
    words = text.split()  # Splits on any whitespace into a `list[str]` of words
    if not words:
        return []
    chunks: list[str] = []  # Explicit type annotation for an empty list of strings
    step = chunk_size - overlap  # How far the sliding window advances each turn
    for start in range(0, len(words), step):
        # List slicing `[start : start + chunk_size]` safely caps at the end of `words`
        piece = words[start : start + chunk_size]
        chunks.append(" ".join(piece))  # Glue words back into a space-separated string
        # Stop once this chunk reaches the end of `words` so we don't emit tiny trailing tails
        if start + chunk_size >= len(words):
            break
    return chunks


def tokenize(text: str) -> list[str]:
    """Lowercase `text` and extract alphanumeric/underscore tokens like `err_503`."""
    # Raw string `r"..."` keeps regex syntax clean; `[a-z0-9_]+` matches 1+ word chars
    return re.findall(r"[a-z0-9_]+", text.lower())


def cosine_similarity(a: list[float], b: list[float]) -> float:
    """Measure the cosine of the angle between vectors `a` and `b` (0.0 to 1.0 here)."""
    # `zip(a, b)` pairs elements `(a[0], b[0]), (a[1], b[1]), ...` for the dot product
    dot = sum(x * y for x, y in zip(a, b))
    # Euclidean norm (length) = sqrt(sum of squares)
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    # Guard against ZeroDivisionError if either vector is all zeros
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (norm_a * norm_b)


def reciprocal_rank_fusion(ranked_lists: list[list[str]], k: int = 60) -> list[tuple[str, float]]:
    """Combine multiple ranked doc-ID lists using RRF: `sum(1 / (k + rank))`.

    `k: int = 60` is a default parameter (standard smoothing constant in RRF).
    Returns `(doc_id, fused_score)` tuples sorted highest-score first.
    """
    scores: dict[str, float] = {}
    for doc_list in ranked_lists:
        # `enumerate(..., start=1)` gives 1-based ranks (`1, 2, 3...`), not 0-based
        for rank, doc_id in enumerate(doc_list, start=1):
            # `scores.get(doc_id, 0.0)` avoids KeyError the first time we see `doc_id`
            scores[doc_id] = scores.get(doc_id, 0.0) + (1.0 / (k + rank))
    # `lambda pair: pair[1]` sorts by the float score; `reverse=True` puts highest first
    return sorted(scores.items(), key=lambda pair: pair[1], reverse=True)


def main() -> None:
    """Run Part A (chunking & cosine basics) and Part B (hybrid RAG with RRF)."""
    # ------------------------------------------------------------------
    # PART A: Simple Chunking & Cosine Similarity Math
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE CHUNKING & COSINE BASICS ===")
    sample = "one two three four five six seven"
    print("Chunks (size=4, overlap=1):", chunk_text(sample, chunk_size=4, overlap=1))
    # `round(..., 3)` displays 3 decimal places (`0.707` = 1 / sqrt(2), a 45-degree angle)
    print("Cosine([1, 1, 0], [1, 0, 0]):", round(cosine_similarity([1.0, 1.0, 0.0], [1.0, 0.0, 0.0]), 3), "\n")

    # ------------------------------------------------------------------
    # PART B: Hybrid Search (Keyword + Vector Cosine + RRF)
    # ------------------------------------------------------------------
    print("=== PART B: HYBRID RAG RETRIEVAL (KEYWORD + VECTOR + RRF) ===")
    docs = {
        "doc_1": "Checkout API latency spikes often cause HTTP ERR_503 timeouts.",
        "doc_2": "Password reset tokens expire after 15 minutes for security.",
        "doc_3": "ERR_503 mitigation: scale checkout worker pool and check database locks.",
    }
    query = "ERR_503 checkout latency"
    q_tokens = tokenize(query)

    # 1. Keyword ranking: count how many unique query tokens appear in each document
    kw_scores = {
        doc_id: sum(1 for tok in set(q_tokens) if tok in set(tokenize(text)))
        for doc_id, text in docs.items()
    }
    keyword_ranked = [d for d, _ in sorted(kw_scores.items(), key=lambda p: p[1], reverse=True)]

    # 2. Bag-of-words cosine ranking: build one shared sorted vocabulary with set union `|`
    vocab = sorted({tok for text in docs.values() for tok in tokenize(text)} | set(q_tokens))

    def to_vec(tokens: list[str]) -> list[float]:
        """Convert a token list into a float count vector aligned with `vocab`."""
        return [float(tokens.count(term)) for term in vocab]

    q_vec = to_vec(q_tokens)
    vec_scores = {doc_id: cosine_similarity(q_vec, to_vec(tokenize(text))) for doc_id, text in docs.items()}
    vector_ranked = [d for d, _ in sorted(vec_scores.items(), key=lambda p: p[1], reverse=True)]

    # 3. Reciprocal Rank Fusion merges both ranked lists without raw-score scaling issues
    fused = reciprocal_rank_fusion([keyword_ranked, vector_ranked])
    print("Keyword ranking:", keyword_ranked)
    print("Vector ranking :", vector_ranked)
    print("Fused RRF top  :", [(doc_id, round(score, 4)) for doc_id, score in fused])


if __name__ == "__main__":
    main()
