"""Lesson 17 Example: Chunking & Cosine Similarity -> Hybrid RAG with RRF.

Run this file:
    python module_06_persistence_and_hybrid_rag/lessons/lesson_17_chunking_embeddings_and_hybrid_rag/example_17.py
"""

import math
import re


def chunk_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    """Split `text` into overlapping word chunks."""
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Require 0 <= overlap < chunk_size")
    words = text.split()
    if not words:
        return []
    chunks: list[str] = []
    step = chunk_size - overlap
    for start in range(0, len(words), step):
        piece = words[start : start + chunk_size]
        chunks.append(" ".join(piece))
        if start + chunk_size >= len(words):
            break
    return chunks


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9_]+", text.lower())


def cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (norm_a * norm_b)


def reciprocal_rank_fusion(ranked_lists: list[list[str]], k: int = 60) -> list[tuple[str, float]]:
    """Combine multiple ranked doc-ID lists using RRF: sum(1 / (k + rank))."""
    scores: dict[str, float] = {}
    for doc_list in ranked_lists:
        for rank, doc_id in enumerate(doc_list, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + (1.0 / (k + rank))
    return sorted(scores.items(), key=lambda pair: pair[1], reverse=True)


def main() -> None:
    # ------------------------------------------------------------------
    # PART A: Simple Chunking & Cosine Similarity Math
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE CHUNKING & COSINE BASICS ===")
    sample = "one two three four five six seven"
    print("Chunks (size=4, overlap=1):", chunk_text(sample, chunk_size=4, overlap=1))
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

    # 1. Keyword ranking (exact token overlap count)
    kw_scores = {
        doc_id: sum(1 for tok in set(q_tokens) if tok in set(tokenize(text)))
        for doc_id, text in docs.items()
    }
    keyword_ranked = [d for d, _ in sorted(kw_scores.items(), key=lambda p: p[1], reverse=True)]

    # 2. Dense-style bag-of-words cosine ranking
    vocab = sorted({tok for text in docs.values() for tok in tokenize(text)} | set(q_tokens))

    def to_vec(tokens: list[str]) -> list[float]:
        return [float(tokens.count(term)) for term in vocab]

    q_vec = to_vec(q_tokens)
    vec_scores = {doc_id: cosine_similarity(q_vec, to_vec(tokenize(text))) for doc_id, text in docs.items()}
    vector_ranked = [d for d, _ in sorted(vec_scores.items(), key=lambda p: p[1], reverse=True)]

    # 3. Reciprocal Rank Fusion
    fused = reciprocal_rank_fusion([keyword_ranked, vector_ranked])
    print("Keyword ranking:", keyword_ranked)
    print("Vector ranking :", vector_ranked)
    print("Fused RRF top  :", [(doc_id, round(score, 4)) for doc_id, score in fused])


if __name__ == "__main__":
    main()
