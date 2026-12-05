"""Module 06 Project: Enterprise Policy & Runbook Copilot with SQLite + Hybrid RAG + Citations.

WHAT WE ARE BUILDING:
- An end-to-end `PolicyCopilot` combining:
  1. Overlapping document chunking (`chunk_document` -> `DocChunk`).
  2. Hybrid retrieval (`HybridRetriever`) fusing exact keyword overlap and
     bag-of-words TF cosine similarity via Reciprocal Rank Fusion (`1 / (60 + rank)`).
  3. A 3-gate deterministic citation verifier (`verify_citations`) that blocks
     missing, fabricated, or ungrounded `[chunk_id]` citations.
  4. Durable SQLite turn persistence (`SQLiteSessionStore`) keyed by `thread_id`.

WHY IT MATTERS:
- Production enterprise copilots must retrieve both exact error codes (`ERR_503`)
  and semantic concepts, verify every claim against retrieved evidence before
  answering, and persist verified turns to disk across restarts.

HOW IT WORKS:
1. `chunk_document` slices runbooks/policies into overlapping `DocChunk` records.
2. `HybridRetriever.search` ranks chunks with keyword overlap + cosine similarity
   and merges both rankings with RRF.
3. `PolicyCopilot.ask` generates a draft answer, runs `verify_citations`, and
   only persists the turn to `SQLiteSessionStore` if verification passes.

Run this file:
    python module_06_persistence_and_hybrid_rag/project_hybrid_rag_copilot/rag_copilot.py
"""

import json       # Serializes/deserializes citation lists for SQLite TEXT storage
import math       # Provides `math.sqrt()` for vector L2 norms in cosine similarity
import re         # Provides regex compilation and tokenization
import sqlite3    # Built-in relational database for durable session history
import tempfile   # Auto-cleaned temporary folder for the runnable demo
from dataclasses import dataclass  # Concise structured data container for `DocChunk`
from pathlib import Path           # Cross-platform filesystem paths (`/` operator)
from typing import Callable        # Type hint for injectable `answer_generator` functions


# Raw string `r"..."` + escaped `\[` / `\]` + capture group `(...)` extracts inner chunk IDs.
CITATION_RE = re.compile(r"\[([a-zA-Z0-9_]+)\]")


@dataclass
class DocChunk:
    """Single indexed text chunk with a unique `chunk_id` and source document ID."""

    chunk_id: str
    source: str
    text: str


def tokenize(text: str) -> list[str]:
    """Lowercase `text` and extract alphanumeric/underscore tokens (e.g., `err_503`)."""
    return re.findall(r"[a-z0-9_]+", text.lower())


def chunk_document(doc_id: str, text: str, chunk_size: int = 18, overlap: int = 4) -> list[DocChunk]:
    """Split a document into overlapping `DocChunk` objects."""
    # Guard against `overlap >= chunk_size` which would make `step <= 0` and stall `range()`.
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Require 0 <= overlap < chunk_size")
    words = text.split()
    if not words:
        return []
    chunks: list[DocChunk] = []
    step = chunk_size - overlap
    for idx, start in enumerate(range(0, len(words), step)):
        piece = " ".join(words[start : start + chunk_size])
        chunks.append(DocChunk(chunk_id=f"{doc_id}_{idx}", source=doc_id, text=piece))
        # Stop once this window reaches the end of `words` so we don't emit tiny trailing tails.
        if start + chunk_size >= len(words):
            break
    return chunks


def cosine_similarity(a: list[float], b: list[float]) -> float:
    """Compute cosine similarity between two equal-length float vectors (0.0 to 1.0 here)."""
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    # Zero-norm guard prevents `ZeroDivisionError` when a query shares no vocab terms.
    if na == 0.0 or nb == 0.0:
        return 0.0
    return dot / (na * nb)


class HybridRetriever:
    """Combines exact keyword overlap and TF cosine similarity using RRF."""

    def __init__(self, chunks: list[DocChunk]) -> None:
        """Index chunks, pre-tokenize their text, and build a shared sorted vocabulary."""
        self._chunks = {c.chunk_id: c for c in chunks}
        self._tokens = {c.chunk_id: tokenize(c.text) for c in chunks}
        # Nested set comprehension collects all unique tokens across chunks; `sorted` aligns vector indices.
        self._vocab = sorted({t for toks in self._tokens.values() for t in toks})

    def _to_vec(self, tokens: list[str]) -> list[float]:
        """Convert `tokens` into a term-frequency vector aligned with `self._vocab`."""
        return [float(tokens.count(term)) for term in self._vocab]

    def search(self, query: str, top_k: int = 2) -> list[DocChunk]:
        """Return up to `top_k` chunks ranked by Hybrid Search (Keyword + Cosine + RRF)."""
        q_tokens = tokenize(query)
        if not q_tokens or not self._chunks:
            return []

        # 1. Exact keyword overlap ranking
        q_set = set(q_tokens)
        kw_ranked = [
            cid
            for cid, _ in sorted(
                ((cid, sum(1 for t in q_set if t in set(toks))) for cid, toks in self._tokens.items()),
                key=lambda pair: pair[1],
                reverse=True,
            )
        ]

        # 2. Bag-of-words TF cosine similarity ranking
        q_vec = self._to_vec(q_tokens)
        vec_ranked = [
            cid
            for cid, _ in sorted(
                ((cid, cosine_similarity(q_vec, self._to_vec(toks))) for cid, toks in self._tokens.items()),
                key=lambda pair: pair[1],
                reverse=True,
            )
        ]

        # 3. Reciprocal Rank Fusion (1-based ranks via `enumerate(..., start=1)`)
        rrf: dict[str, float] = {}
        for ranked in (kw_ranked, vec_ranked):
            for rank, cid in enumerate(ranked, start=1):
                rrf[cid] = rrf.get(cid, 0.0) + (1.0 / (60 + rank))

        top_ids = [cid for cid, _ in sorted(rrf.items(), key=lambda p: p[1], reverse=True)[:top_k]]
        return [self._chunks[cid] for cid in top_ids]


def verify_citations(answer: str, retrieved: list[DocChunk]) -> tuple[bool, str]:
    """Verify answer cites only retrieved chunk IDs and is lexically grounded."""
    # Gate 1: Require at least one `[chunk_id]` citation
    cited = CITATION_RE.findall(answer)
    if not cited:
        return (False, "Missing citations")

    # Gate 2: Reject fabricated citation IDs using set difference (`-`)
    by_id = {c.chunk_id: c for c in retrieved}
    unknown = sorted(set(cited) - set(by_id.keys()))
    if unknown:
        return (False, f"Fabricated citations: {unknown}")

    # Gate 3: Require >= 2 shared 4+ char content words (excluding citation IDs themselves)
    evidence_words = set()
    for cid in set(cited):
        evidence_words.update(w for w in tokenize(by_id[cid].text) if len(w) >= 4)

    answer_words = {w for w in tokenize(answer) if len(w) >= 4} - set(cited)
    if len(answer_words & evidence_words) < 2:
        return (False, "Insufficient evidence overlap with cited chunks")
    return (True, "Verified")


class SQLiteSessionStore:
    """Durable SQLite turn history per thread_id."""

    def __init__(self, db_path: Path) -> None:
        """Open `db_path` and create `session_turns` table if it does not already exist."""
        self._conn = sqlite3.connect(db_path)
        # `with self._conn:` commits the DDL transaction without closing the connection.
        with self._conn:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS session_turns (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    thread_id TEXT NOT NULL,
                    question TEXT NOT NULL,
                    answer TEXT NOT NULL,
                    citations_json TEXT NOT NULL
                )
                """
            )

    def save_turn(self, thread_id: str, question: str, answer: str, citations: list[str]) -> None:
        """Persist one verified Q&A turn for `thread_id` using `?` parameterized SQL."""
        with self._conn:
            self._conn.execute(
                "INSERT INTO session_turns (thread_id, question, answer, citations_json) VALUES (?, ?, ?, ?)",
                (thread_id, question, answer, json.dumps(citations)),
            )

    def load_turns(self, thread_id: str) -> list[dict[str, object]]:
        """Load all saved turns for `thread_id` in chronological order (`ORDER BY id ASC`)."""
        # `(thread_id,)` has a trailing comma because SQLite requires a 1-item tuple, not a str!
        rows = self._conn.execute(
            "SELECT question, answer, citations_json FROM session_turns WHERE thread_id = ? ORDER BY id ASC",
            (thread_id,),
        ).fetchall()
        return [
            {"question": str(q), "answer": str(a), "citations": list(json.loads(cj))}
            for q, a, cj in rows
        ]

    def close(self) -> None:
        """Close the SQLite connection to release OS file locks cleanly."""
        self._conn.close()


class PolicyCopilot:
    """End-to-end Hybrid RAG Copilot with citation guardrails and SQLite persistence."""

    def __init__(
        self,
        retriever: HybridRetriever,
        store: SQLiteSessionStore,
        answer_generator: Callable[[str, list[DocChunk]], str] | None = None,
    ) -> None:
        """Wire together the retriever, SQLite store, and optional custom generator."""
        self._retriever = retriever
        self._store = store
        self._generator = answer_generator or self._default_generator

    @staticmethod
    def _default_generator(question: str, chunks: list[DocChunk]) -> str:
        """Deterministic fallback generator that cites the top retrieved chunk."""
        top = chunks[0]
        return f"Based on policy/runbook evidence: {top.text} [{top.chunk_id}]"

    def ask(self, thread_id: str, question: str, top_k: int = 2) -> dict[str, object]:
        """Retrieve evidence, generate a draft, verify citations, and persist if valid."""
        retrieved = self._retriever.search(question, top_k=top_k)
        if not retrieved:
            return {"verified": False, "answer": "No relevant policy chunks found.", "citations": []}

        draft = self._generator(question, retrieved)
        ok, reason = verify_citations(draft, retrieved)
        if not ok:
            # Blocked drafts are never written to `SQLiteSessionStore`.
            return {"verified": False, "reason": reason, "answer": "Blocked by citation verifier.", "citations": []}

        citations = sorted(set(CITATION_RE.findall(draft)))
        self._store.save_turn(thread_id, question, draft, citations)
        return {"verified": True, "answer": draft, "citations": citations}


def main() -> None:
    """Run an end-to-end demo indexing a policy + runbook and persisting 2 verified turns."""
    docs = {
        "refund_policy": "Standard refunds under $100 are auto-approved within 14 days. Enterprise refunds over $100 require finance approval.",
        "outage_runbook": "When ERR_503 occurs on checkout-api, inspect database connection pool saturation and restart edge workers.",
    }
    chunks = [c for doc_id, text in docs.items() for c in chunk_document(doc_id, text, chunk_size=16, overlap=3)]
    retriever = HybridRetriever(chunks)

    with tempfile.TemporaryDirectory() as tmp:
        db = Path(tmp) / "copilot.db"
        store = SQLiteSessionStore(db)
        copilot = PolicyCopilot(retriever, store)

        r1 = copilot.ask("ops-session-1", "How do we mitigate ERR_503 on checkout-api?")
        r2 = copilot.ask("ops-session-1", "When are refunds under $100 auto-approved?")
        history = store.load_turns("ops-session-1")
        store.close()  # Release file lock before `TemporaryDirectory` cleans up

        print("Q1:", r1)
        print("Q2:", r2)
        print("Persisted SQLite turns:", len(history))


if __name__ == "__main__":
    main()
