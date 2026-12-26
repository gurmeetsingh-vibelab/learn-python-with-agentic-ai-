"""Lesson 64 Example: Keyword Search with TF-IDF & Simplified BM25.

Demonstrates pure-Python lexical retrieval for enterprise agents:
- Tokenization that keeps hyphenated error codes (`E503-AUTH`) and policy IDs (`POL-104`) intact
- Stop-word removal and `collections.Counter` term frequencies
- Document frequency & IDF weighting with `math.log`
- Simplified BM25 scoring (`k1`, `b`, average document length)
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import math
import re

STOP_WORDS: frozenset[str] = frozenset(
    {
        "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
        "in", "is", "it", "of", "on", "or", "the", "to", "with",
    }
)

TOKEN_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    doc_id: str
    text: str


def tokenize(text: str, drop_stop_words: bool = True) -> list[str]:
    """Lowercase text and keep words, numbers, and hyphenated codes intact."""
    tokens = TOKEN_RE.findall(text.lower())
    if drop_stop_words:
        return [tok for tok in tokens if tok not in STOP_WORDS]
    return tokens


def compute_idf(tokenized_docs: list[list[str]]) -> dict[str, float]:
    """Compute smoothed BM25-style IDF: log(1 + (N - df + 0.5) / (df + 0.5))."""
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


class BM25Index:
    """Minimal pure-Python BM25 keyword retriever."""

    def __init__(self, chunks: list[Chunk], k1: float = 1.5, b: float = 0.75) -> None:
        self.chunks = chunks
        self.k1 = k1
        self.b = b
        self.tokenized = [tokenize(ch.text) for ch in chunks]
        self.term_freqs = [Counter(tokens) for tokens in self.tokenized]
        self.doc_lengths = [len(tokens) for tokens in self.tokenized]
        self.avg_dl = (
            sum(self.doc_lengths) / len(self.doc_lengths) if self.doc_lengths else 0.0
        )
        self.idf = compute_idf(self.tokenized)

    def score(self, query: str, doc_index: int) -> float:
        """Compute the BM25 score of a single chunk for `query`."""
        if self.avg_dl == 0.0:
            return 0.0

        query_terms = tokenize(query)
        tf_map = self.term_freqs[doc_index]
        dl = self.doc_lengths[doc_index]
        total = 0.0

        for term in query_terms:
            tf = tf_map.get(term, 0)
            if tf == 0:
                continue
            idf = self.idf.get(term, 0.0)
            denom = tf + self.k1 * (1.0 - self.b + self.b * (dl / self.avg_dl))
            total += idf * ((tf * (self.k1 + 1.0)) / denom)

        return total

    def search(self, query: str, top_k: int = 3) -> list[tuple[Chunk, float]]:
        """Return top-k `(Chunk, score)` pairs sorted by descending BM25 score."""
        scored = [
            (chunk, self.score(query, idx))
            for idx, chunk in enumerate(self.chunks)
        ]
        scored = [pair for pair in scored if pair[1] > 0.0]
        scored.sort(key=lambda pair: pair[1], reverse=True)
        return scored[:top_k]


def main() -> None:
    chunks = [
        Chunk(
            "RB-AUTH#c0",
            "RB-AUTH",
            "Error E503-AUTH means the auth-gateway signing service timed out.",
        ),
        Chunk(
            "POL-104#c0",
            "POL-104",
            "Policy POL-104: Refunds of $500 or more require finance director approval.",
        ),
        Chunk(
            "RB-BILL#c0",
            "RB-BILL",
            "Billing service timeouts emit error E504-BILL; retry with backoff.",
        ),
        Chunk(
            "POL-202#c0",
            "POL-202",
            "Policy POL-202: Rotate production service tokens every 90 days.",
        ),
    ]

    index = BM25Index(chunks)
    print("Tokenized RB-AUTH#c0:", tokenize(chunks[0].text))
    print(
        f"IDF('e503-auth')={index.idf['e503-auth']:.3f} vs "
        f"IDF('service')={index.idf['service']:.3f}\n"
    )

    for query in ["E503-AUTH timeout", "POL-104 approval", "service error"]:
        print(f"Query: {query!r}")
        for ch, score in index.search(query, top_k=2):
            print(f"  {score:.3f}  [{ch.chunk_id}] {ch.text}")
        print()


if __name__ == "__main__":
    main()
