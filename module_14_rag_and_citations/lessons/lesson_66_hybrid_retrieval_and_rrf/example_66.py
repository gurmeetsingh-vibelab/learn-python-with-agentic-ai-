"""Lesson 66 Example: Hybrid Retrieval & Reciprocal Rank Fusion (RRF).

Demonstrates why combining lexical (BM25) and semantic (cosine) rankings beats
either retriever alone:
- Keyword-only excels on exact IDs (`E503-AUTH`, `POL-104`) but misses paraphrases
- Vector-only excels on paraphrases ("money back") but can dilute exact IDs
- Reciprocal Rank Fusion (`1 / (k + rank)`) merges incompatible score scales cleanly
- Deduplicating hits and returning a transparent per-retriever score breakdown
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import hashlib
import math
import re

TOKEN_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
STOP_WORDS: frozenset[str] = frozenset(
    {"a", "an", "and", "are", "for", "how", "i", "in", "is", "my", "of", "on", "the", "to"}
)
CONCEPT_GROUPS: tuple[tuple[str, ...], ...] = (
    ("refund", "refunds", "money", "back", "reimburse", "credit", "charge"),
    ("approve", "approval", "director", "signoff", "permission"),
    ("stolen", "lost", "laptop", "computer", "breach", "revoke", "security"),
    ("auth", "login", "signin", "token", "timeout", "latency", "outage"),
)


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    doc_id: str
    text: str


@dataclass(frozen=True)
class FusedHit:
    chunk: Chunk
    rrf_score: float
    bm25_rank: int | None
    vector_rank: int | None
    bm25_score: float
    vector_score: float


def tokenize(text: str) -> list[str]:
    return [t for t in TOKEN_RE.findall(text.lower()) if t not in STOP_WORDS]


def bm25_search(query: str, chunks: list[Chunk], top_k: int = 5) -> list[tuple[Chunk, float]]:
    tokenized = [tokenize(ch.text) for ch in chunks]
    doc_lens = [len(t) for t in tokenized]
    avg_dl = sum(doc_lens) / len(doc_lens) if doc_lens else 0.0
    if avg_dl == 0.0:
        return []

    df: Counter[str] = Counter()
    for toks in tokenized:
        for term in set(toks):
            df[term] += 1
    n = len(chunks)
    idf = {
        term: math.log(1.0 + (n - freq + 0.5) / (freq + 0.5))
        for term, freq in df.items()
    }
    q_terms = tokenize(query)
    scored: list[tuple[Chunk, float]] = []
    for ch, toks, dl in zip(chunks, tokenized, doc_lens, strict=True):
        tf_map = Counter(toks)
        total = 0.0
        for term in q_terms:
            tf = tf_map.get(term, 0)
            if tf == 0:
                continue
            denom = tf + 1.5 * (1.0 - 0.75 + 0.75 * (dl / avg_dl))
            total += idf.get(term, 0.0) * ((tf * 2.5) / denom)
        if total > 0.0:
            scored.append((ch, total))
    scored.sort(key=lambda pair: pair[1], reverse=True)
    return scored[:top_k]


def _embed(text: str) -> list[float]:
    buckets = 8
    vec = [0.0] * (len(CONCEPT_GROUPS) + buckets)
    lowered = text.lower()
    words = re.findall(r"[a-z0-9]+", lowered)
    for idx, keywords in enumerate(CONCEPT_GROUPS):
        for w in words:
            if w in keywords:
                vec[idx] += 2.0
    compact = re.sub(r"[^a-z0-9]+", " ", lowered).strip()
    offset = len(CONCEPT_GROUPS)
    for i in range(max(0, len(compact) - 2)):
        tri = compact[i : i + 3]
        if " " not in tri:
            h = hashlib.blake2b(tri.encode("utf-8"), digest_size=4).digest()
            vec[offset + (int.from_bytes(h, "big") % buckets)] += 0.25
    return vec


def _cosine(a: list[float], b: list[float]) -> float:
    mag_a = math.sqrt(sum(x * x for x in a))
    mag_b = math.sqrt(sum(y * y for y in b))
    if mag_a == 0.0 or mag_b == 0.0:
        return 0.0
    return sum(x * y for x, y in zip(a, b, strict=True)) / (mag_a * mag_b)


def vector_search(query: str, chunks: list[Chunk], top_k: int = 5) -> list[tuple[Chunk, float]]:
    q_vec = _embed(query)
    scored = [(ch, _cosine(q_vec, _embed(ch.text))) for ch in chunks]
    scored = [pair for pair in scored if pair[1] > 0.0]
    scored.sort(key=lambda pair: pair[1], reverse=True)
    return scored[:top_k]


def reciprocal_rank_fusion(
    bm25_hits: list[tuple[Chunk, float]],
    vector_hits: list[tuple[Chunk, float]],
    rrf_k: int = 60,
    top_k: int = 3,
) -> list[FusedHit]:
    """Fuse two ranked lists using `1 / (rrf_k + rank)` (1-based ranks)."""
    by_id: dict[str, dict[str, object]] = {}

    for rank, (chunk, score) in enumerate(bm25_hits, start=1):
        entry = by_id.setdefault(
            chunk.chunk_id,
            {
                "chunk": chunk,
                "rrf": 0.0,
                "bm25_rank": None,
                "vector_rank": None,
                "bm25_score": 0.0,
                "vector_score": 0.0,
            },
        )
        entry["rrf"] = float(entry["rrf"]) + (1.0 / (rrf_k + rank))
        entry["bm25_rank"] = rank
        entry["bm25_score"] = score

    for rank, (chunk, score) in enumerate(vector_hits, start=1):
        entry = by_id.setdefault(
            chunk.chunk_id,
            {
                "chunk": chunk,
                "rrf": 0.0,
                "bm25_rank": None,
                "vector_rank": None,
                "bm25_score": 0.0,
                "vector_score": 0.0,
            },
        )
        entry["rrf"] = float(entry["rrf"]) + (1.0 / (rrf_k + rank))
        entry["vector_rank"] = rank
        entry["vector_score"] = score

    fused = [
        FusedHit(
            chunk=entry["chunk"],  # type: ignore[arg-type]
            rrf_score=float(entry["rrf"]),
            bm25_rank=entry["bm25_rank"],  # type: ignore[arg-type]
            vector_rank=entry["vector_rank"],  # type: ignore[arg-type]
            bm25_score=float(entry["bm25_score"]),
            vector_score=float(entry["vector_score"]),
        )
        for entry in by_id.values()
    ]
    fused.sort(key=lambda h: (-h.rrf_score, h.chunk.chunk_id))
    return fused[:top_k]


def main() -> None:
    chunks = [
        Chunk("POL-104#c0", "POL-104", "Refunds over $500 require finance director approval."),
        Chunk("POL-301#c0", "POL-301", "Report a stolen laptop to security to revoke tokens."),
        Chunk("RB-AUTH#c0", "RB-AUTH", "Error E503-AUTH means auth signing timed out."),
        Chunk("RB-AUTH#c1", "RB-AUTH", "Escalate login outage incidents after ten minutes."),
    ]

    queries = [
        "How do I get my money back for a large charge?",
        "E503-AUTH timeout",
        "stolen laptop token revoke",
    ]

    for query in queries:
        b_hits = bm25_search(query, chunks, top_k=3)
        v_hits = vector_search(query, chunks, top_k=3)
        fused = reciprocal_rank_fusion(b_hits, v_hits, rrf_k=60, top_k=2)

        print(f"Query: {query!r}")
        print(f"  BM25 top:   {[(c.chunk_id, round(s, 3)) for c, s in b_hits[:2]]}")
        print(f"  Vector top: {[(c.chunk_id, round(s, 3)) for c, s in v_hits[:2]]}")
        print("  Hybrid RRF:")
        for hit in fused:
            print(
                f"    rrf={hit.rrf_score:.4f} [{hit.chunk.chunk_id}] "
                f"(bm25_rank={hit.bm25_rank}, vec_rank={hit.vector_rank})"
            )
        print()


if __name__ == "__main__":
    main()
