# Lesson 63 Solution: Document Loading & Chunking

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Document:
    doc_id: str
    title: str
    section: str
    text: str


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    doc_id: str
    section: str
    chunk_index: int
    text: str


# --- Task 1: Load raw dicts into Document objects ---
def load_documents(raw_items: list[dict[str, str]]) -> list[Document]:
    """Convert raw dicts (doc_id, title, section, text) into Document instances."""
    return [
        Document(
            doc_id=item["doc_id"],
            title=item["title"],
            section=item["section"],
            text=item["text"],
        )
        for item in raw_items
    ]


# --- Task 2: Sliding-window word chunker with metadata ---
def chunk_words(
    doc: Document,
    chunk_size: int = 10,
    overlap: int = 3,
) -> list[Chunk]:
    """Split doc.text into overlapping word chunks while preserving metadata."""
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


# --- Task 3: Index a list of documents into one flat chunk list ---
def build_chunk_corpus(
    docs: list[Document],
    chunk_size: int = 10,
    overlap: int = 3,
) -> list[Chunk]:
    """Chunk every document in order and return a single flat list of Chunks."""
    corpus: list[Chunk] = []
    for doc in docs:
        corpus.extend(chunk_words(doc, chunk_size=chunk_size, overlap=overlap))
    return corpus


# ================= CHECKS (do not edit below) =================
def _run_checks() -> None:
    print("=== Lesson 63 Exercise Checks ===")

    raw = [
        {
            "doc_id": "POL-101",
            "title": "Travel Policy",
            "section": "expenses",
            "text": (
                "Employees must submit hotel receipts within seven days after "
                "returning home. Meals over $75 require manager approval and "
                "an itemized invoice."
            ),
        },
        {
            "doc_id": "RB-DB",
            "title": "Database Failover",
            "section": "ops",
            "text": "If primary replica lag exceeds 30 seconds pause batch imports immediately.",
        },
    ]

    docs = load_documents(raw)
    if len(docs) == 2 and isinstance(docs[0], Document) and docs[0].doc_id == "POL-101":
        print("[PASS] Task 1: load_documents created typed Document objects.")
    elif not docs:
        print("[TODO] Task 1: load_documents returned an empty list.")
    else:
        print(f"[FAIL] Task 1: unexpected docs={docs!r}.")

    sample_doc = Document(
        doc_id="POL-101",
        title="Travel Policy",
        section="expenses",
        text=(
            "Employees must submit hotel receipts within seven days after "
            "returning home. Meals over $75 require manager approval and "
            "an itemized invoice."
        ),
    )
    chunks = chunk_words(sample_doc, chunk_size=10, overlap=3)
    bad_overlap_raised = False
    try:
        chunk_words(sample_doc, chunk_size=5, overlap=5)
    except ValueError:
        bad_overlap_raised = True

    if not chunks:
        print("[TODO] Task 2: chunk_words returned an empty list.")
    elif (
        len(chunks) == 3
        and chunks[0].chunk_id == "POL-101#c0"
        and chunks[1].chunk_id == "POL-101#c1"
        and chunks[1].section == "expenses"
        and chunks[2].chunk_index == 2
        and any("within seven days after returning" in c.text for c in chunks)
        and bad_overlap_raised
    ):
        print("[PASS] Task 2: chunk_words produced overlapping chunks with valid metadata and guards.")
    else:
        print(
            f"[FAIL] Task 2: count={len(chunks)}, bad_overlap_raised={bad_overlap_raised}, "
            f"chunks={[c.chunk_id for c in chunks]!r}."
        )

    corpus = build_chunk_corpus(docs, chunk_size=10, overlap=3) if docs else []
    if not corpus:
        print("[TODO] Task 3: build_chunk_corpus returned an empty list.")
    elif (
        len(corpus) == 5
        and corpus[0].doc_id == "POL-101"
        and corpus[-1].doc_id == "RB-DB"
    ):
        print("[PASS] Task 3: build_chunk_corpus flattened chunks from all documents.")
    else:
        print(f"[FAIL] Task 3: len={len(corpus)}, doc_ids={[c.doc_id for c in corpus]!r}.")


if __name__ == "__main__":
    _run_checks()
