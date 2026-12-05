"""Lesson 17 Example: Chunking & Cosine Similarity -> Hybrid RAG with RRF.

THE BIG PICTURE:
- This lesson is Step 2 of 3 in building the Hybrid RAG Copilot
  (`project_hybrid_rag_copilot`):
    Step 1 (Lesson 16): Durable SQLite persistence for sessions & checkpoints.
    Step 2 (Lesson 17): Overlapping chunking + Hybrid RAG (Keyword + Vector + RRF).
    Step 3 (Lesson 18): Deterministic citation & grounding verification gate.

THE PROBLEM WE ARE SOLVING:
- Zero-overlap chunking slices facts in half at chunk boundaries.
- Vector-only search struggles with exact rare identifiers like `ERR_503`, while
  keyword-only search misses paraphrased concepts.
- Hybrid RAG + Reciprocal Rank Fusion (RRF) combines both signals without
  fragile score-scaling hacks.

HOW IT WORKS:
- Part A: Slides a `chunk_text` window over a runbook snippet and computes
  `cosine_similarity` between a query vector and a chunk vector.
- Part B: Runs exact keyword matching and bag-of-words cosine similarity on
  incident runbook docs, then merges both ranked lists via `reciprocal_rank_fusion`.

Run this file:
    python module_06_persistence_and_hybrid_rag/lessons/lesson_17_chunking_embeddings_and_hybrid_rag/example_17.py
    python module_06_persistence_and_hybrid_rag/lessons/lesson_17_chunking_embeddings_and_hybrid_rag/example_17.py --no-interactive
"""

import math  # Provides `math.sqrt()` to compute vector lengths (L2 norms)
import re    # Provides `re.findall()` for simple word/code tokenization
import sys   # Used to check `sys.stdin.isatty()` and CLI flags like `--no-interactive`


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
    """Combine multiple ranked doc-ID lists using RRF: `sum(1 / (k + rank))`."""
    scores: dict[str, float] = {}
    for doc_list in ranked_lists:
        # `enumerate(..., start=1)` gives 1-based ranks (`1, 2, 3...`), not 0-based
        for rank, doc_id in enumerate(doc_list, start=1):
            # `scores.get(doc_id, 0.0)` avoids KeyError the first time we see `doc_id`
            scores[doc_id] = scores.get(doc_id, 0.0) + (1.0 / (k + rank))
    # `lambda pair: pair[1]` sorts by the float score; `reverse=True` puts highest first
    return sorted(scores.items(), key=lambda pair: pair[1], reverse=True)


def hybrid_search(query: str, docs: dict[str, str]) -> tuple[list[str], list[str], list[tuple[str, float]]]:
    """Run keyword ranking, bag-of-words cosine ranking, and RRF fusion."""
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
        return [float(tokens.count(term)) for term in vocab]

    q_vec = to_vec(q_tokens)
    vec_scores = {doc_id: cosine_similarity(q_vec, to_vec(tokenize(text))) for doc_id, text in docs.items()}
    vector_ranked = [d for d, _ in sorted(vec_scores.items(), key=lambda p: p[1], reverse=True)]

    # 3. Reciprocal Rank Fusion merges both ranked lists without raw-score scaling issues
    fused = reciprocal_rank_fusion([keyword_ranked, vector_ranked])
    return keyword_ranked, vector_ranked, fused


def interactive_sandbox(docs: dict[str, str]) -> None:
    """Let the learner test custom search queries against the Hybrid RAG retriever."""
    print("\n--- Interactive Hybrid RAG Sandbox (Enter for default, 'q' to quit) ---")
    while True:
        try:
            query = input("Search query [ERR_503 checkout latency] (or 'q' to quit): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting interactive sandbox.")
            break
        if query.lower() == "q":
            break
        query = query or "ERR_503 checkout latency"
        kw, vec, fused = hybrid_search(query, docs)
        print("  Keyword ranking:", kw)
        print("  Vector ranking :", vec)
        print("  Fused RRF top  :", [(doc_id, round(score, 4)) for doc_id, score in fused])


def main() -> None:
    """Run Part A (runbook chunking & cosine) and Part B (hybrid RAG with RRF)."""
    # ------------------------------------------------------------------
    # PART A: Runbook Chunking & Cosine Similarity Basics
    # ------------------------------------------------------------------
    print("=== PART A: RUNBOOK CHUNKING & COSINE BASICS ===")
    runbook = "ERR_503 checkout latency spikes happen when worker pools saturate database locks"
    print("Runbook chunks (size=5, overlap=2):", chunk_text(runbook, chunk_size=5, overlap=2))
    # Query ["err_503", "checkout"] vs Chunk ["err_503", "latency"] over 3-term vocab
    print("Cosine([1, 1, 0], [1, 0, 1]):", round(cosine_similarity([1.0, 1.0, 0.0], [1.0, 0.0, 1.0]), 3), "\n")

    # ------------------------------------------------------------------
    # PART B: Hybrid Search (Keyword + Vector Cosine + RRF)
    # ------------------------------------------------------------------
    print("=== PART B: HYBRID RAG RETRIEVAL (KEYWORD + VECTOR + RRF) ===")
    docs = {
        "doc_1": "Checkout API latency spikes often cause HTTP ERR_503 timeouts.",
        "doc_2": "Password reset tokens expire after 15 minutes for security.",
        "doc_3": "ERR_503 mitigation: scale checkout worker pool and check database locks.",
    }
    keyword_ranked, vector_ranked, fused = hybrid_search("ERR_503 checkout latency", docs)
    print("Keyword ranking:", keyword_ranked)
    print("Vector ranking :", vector_ranked)
    print("Fused RRF top  :", [(doc_id, round(score, 4)) for doc_id, score in fused])

    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_sandbox(docs)


if __name__ == "__main__":
    main()
