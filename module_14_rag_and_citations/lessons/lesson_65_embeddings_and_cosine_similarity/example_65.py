"""Lesson 65 Example: Embeddings & Cosine Similarity in Pure Python.

Demonstrates semantic retrieval without external ML packages:
- A deterministic `embed_text()` adapter combining concept buckets + char 3-grams
- Vector math from scratch: dot product, magnitude (`math.sqrt`), cosine similarity
- Zero-vector and mismatched-dimension safety guards
- Matching a paraphrased user question to the right enterprise policy
"""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import math
import re

TOKEN_RE = re.compile(r"[a-z0-9]+")

# Concept groups map everyday phrasing to shared semantic dimensions.
CONCEPT_GROUPS: dict[str, tuple[str, ...]] = {
    "billing_refund": ("refund", "refunds", "reimburse", "money", "back", "credit", "charge"),
    "approval": ("approve", "approved", "approval", "signoff", "director", "permission"),
    "auth_login": ("auth", "login", "signin", "sign", "password", "token", "credential", "locked"),
    "security_incident": ("stolen", "lost", "took", "missing", "laptop", "computer", "breach", "security", "revoke"),
    "latency_outage": ("slow", "latency", "timeout", "timed", "down", "outage", "retry", "503"),
    "expense_travel": ("hotel", "flight", "meal", "receipt", "travel", "expense", "perdiem"),
}

CONCEPT_NAMES = tuple(CONCEPT_GROUPS.keys())
NGRAM_BUCKETS = 12


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    text: str


def _stable_bucket(piece: str, num_buckets: int) -> int:
    """Hash a string deterministically across Python runs (unlike built-in hash())."""
    digest = hashlib.blake2b(piece.encode("utf-8"), digest_size=4).digest()
    return int.from_bytes(digest, "big") % num_buckets


def embed_text(text: str) -> list[float]:
    """Return a deterministic float vector: [concept counts..., char-ngram counts...]."""
    vec = [0.0] * (len(CONCEPT_NAMES) + NGRAM_BUCKETS)
    lowered = text.lower()
    words = TOKEN_RE.findall(lowered)

    for idx, concept in enumerate(CONCEPT_NAMES):
        keywords = CONCEPT_GROUPS[concept]
        for word in words:
            if word in keywords:
                vec[idx] += 2.0  # Weight domain concepts higher than raw character n-grams.

    compact = re.sub(r"[^a-z0-9]+", " ", lowered).strip()
    offset = len(CONCEPT_NAMES)
    for i in range(max(0, len(compact) - 2)):
        trigram = compact[i : i + 3]
        if " " in trigram:
            continue
        bucket = _stable_bucket(trigram, NGRAM_BUCKETS)
        vec[offset + bucket] += 0.25

    return vec


def dot_product(a: list[float], b: list[float]) -> float:
    """Return the element-wise sum of products for two equal-length vectors."""
    if len(a) != len(b):
        raise ValueError(f"vector lengths must match: {len(a)} != {len(b)}")
    return sum(x * y for x, y in zip(a, b, strict=True))


def magnitude(vec: list[float]) -> float:
    """Return Euclidean (L2) length of `vec`."""
    return math.sqrt(sum(x * x for x in vec))


def cosine_similarity(a: list[float], b: list[float]) -> float:
    """Return cosine similarity in [-1.0, 1.0], returning 0.0 for zero vectors."""
    if len(a) != len(b):
        raise ValueError(f"vector lengths must match: {len(a)} != {len(b)}")
    mag_a = magnitude(a)
    mag_b = magnitude(b)
    if mag_a == 0.0 or mag_b == 0.0:
        return 0.0
    return dot_product(a, b) / (mag_a * mag_b)


def semantic_search(
    query: str,
    chunks: list[Chunk],
    top_k: int = 2,
) -> list[tuple[Chunk, float]]:
    """Embed `query` and each chunk, then return top-k by cosine similarity."""
    q_vec = embed_text(query)
    scored = [(ch, cosine_similarity(q_vec, embed_text(ch.text))) for ch in chunks]
    scored.sort(key=lambda pair: pair[1], reverse=True)
    return scored[:top_k]


def main() -> None:
    chunks = [
        Chunk(
            "POL-104#c0",
            "Refunds of $500 or more require finance director approval.",
        ),
        Chunk(
            "POL-301#c0",
            "Report a lost or stolen laptop to security so tokens can be revoked.",
        ),
        Chunk(
            "RB-AUTH#c0",
            "Auth service timeout (503) indicates credential verification latency.",
        ),
        Chunk(
            "POL-101#c0",
            "Submit hotel and meal receipts within seven days after travel.",
        ),
    ]

    queries = [
        "How do I get my money back for a big charge?",
        "Someone took my work computer!",
        "Users see slow sign in failures",
    ]

    for query in queries:
        print(f"Query: {query!r}")
        for ch, sim in semantic_search(query, chunks, top_k=2):
            print(f"  cos={sim:.3f}  [{ch.chunk_id}] {ch.text}")
        print()

    zero_sim = cosine_similarity([0.0, 0.0, 0.0], [1.0, 2.0, 3.0])
    print(f"Zero-vector guard check: cosine_similarity([0,0,0], [1,2,3]) = {zero_sim}")


if __name__ == "__main__":
    main()
