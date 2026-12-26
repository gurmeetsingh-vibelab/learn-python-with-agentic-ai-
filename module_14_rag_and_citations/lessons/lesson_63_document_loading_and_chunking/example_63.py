"""Lesson 63 Example: Document Loading & Sliding-Window Chunking.

Demonstrates preparing enterprise policy and runbook documents for RAG:
- Modeling source records with frozen `Document` and `Chunk` dataclasses
- Sliding-window word chunking with `overlap` so key facts aren't split apart
- Character-based chunking for fixed-budget windows
- Preserving `doc_id`, `section`, and `chunk_index` metadata on every chunk
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Document:
    """A raw source document loaded from a policy repo or runbook store."""

    doc_id: str
    title: str
    section: str
    text: str


@dataclass(frozen=True)
class Chunk:
    """A retrieval-sized piece of a Document with traceable provenance."""

    chunk_id: str
    doc_id: str
    section: str
    chunk_index: int
    text: str


def chunk_words(
    doc: Document,
    chunk_size: int = 12,
    overlap: int = 4,
) -> list[Chunk]:
    """Split `doc.text` into overlapping word windows with full metadata."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must satisfy 0 <= overlap < chunk_size")

    words = doc.text.split()
    if not words:
        return []

    step = chunk_size - overlap
    chunks: list[Chunk] = []
    start = 0
    chunk_index = 0

    while start < len(words):
        window = words[start : start + chunk_size]
        chunks.append(
            Chunk(
                chunk_id=f"{doc.doc_id}#c{chunk_index}",
                doc_id=doc.doc_id,
                section=doc.section,
                chunk_index=chunk_index,
                text=" ".join(window),
            )
        )
        if start + chunk_size >= len(words):
            break
        start += step
        chunk_index += 1

    return chunks


def chunk_chars(
    doc: Document,
    max_chars: int = 60,
    overlap: int = 15,
) -> list[Chunk]:
    """Split `doc.text` into overlapping character slices."""
    if max_chars <= 0:
        raise ValueError("max_chars must be positive")
    if overlap < 0 or overlap >= max_chars:
        raise ValueError("overlap must satisfy 0 <= overlap < max_chars")

    cleaned = " ".join(doc.text.split())
    if not cleaned:
        return []

    step = max_chars - overlap
    chunks: list[Chunk] = []
    start = 0
    chunk_index = 0

    while start < len(cleaned):
        piece = cleaned[start : start + max_chars].strip()
        if piece:
            chunks.append(
                Chunk(
                    chunk_id=f"{doc.doc_id}#char{chunk_index}",
                    doc_id=doc.doc_id,
                    section=doc.section,
                    chunk_index=chunk_index,
                    text=piece,
                )
            )
        if start + max_chars >= len(cleaned):
            break
        start += step
        chunk_index += 1

    return chunks


def main() -> None:
    docs = [
        Document(
            doc_id="POL-104",
            title="Refund Approval Policy",
            section="billing",
            text=(
                "Standard refunds under $500 are approved automatically by "
                "support agents. Refunds of $500 or more require finance "
                "director sign-off within two business days. Original payment "
                "methods are credited within five business days."
            ),
        ),
        Document(
            doc_id="RB-AUTH",
            title="Auth Gateway Runbook",
            section="incident-response",
            text=(
                "Error E503-AUTH indicates the token signing service timed "
                "out. Check Redis latency first, then rotate stale gateway "
                "pods. Escalate to the Identity on-call engineer if errors "
                "persist past ten minutes."
            ),
        ),
    ]

    all_chunks: list[Chunk] = []
    for doc in docs:
        all_chunks.extend(chunk_words(doc, chunk_size=12, overlap=4))

    print(f"Loaded {len(docs)} documents -> {len(all_chunks)} overlapping word chunks:\n")
    for ch in all_chunks:
        print(f"  [{ch.chunk_id}] section={ch.section} idx={ch.chunk_index}")
        print(f"    {ch.text}")

    phrase = "support agents. Refunds of $500"
    no_overlap_hits = [
        c.chunk_id
        for c in chunk_words(docs[0], chunk_size=12, overlap=0)
        if phrase in c.text
    ]
    overlap_hits = [
        c.chunk_id
        for c in chunk_words(docs[0], chunk_size=12, overlap=4)
        if phrase in c.text
    ]
    print("\nBoundary preservation check:")
    print(f"  Query phrase: {phrase!r}")
    print(f"  Hits with overlap=0: {no_overlap_hits}")
    print(f"  Hits with overlap=4: {overlap_hits}")

    char_preview = chunk_chars(docs[1], max_chars=55, overlap=15)
    print(f"\nCharacter chunking preview ({len(char_preview)} chunks for {docs[1].doc_id}):")
    for ch in char_preview[:2]:
        print(f"  [{ch.chunk_id}] len={len(ch.text)} -> {ch.text!r}")


if __name__ == "__main__":
    main()
