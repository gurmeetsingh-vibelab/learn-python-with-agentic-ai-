# Lesson 63 Exercise: Document Loading & Chunking
# Complete each # TODO section using dataclasses and sliding-window chunking.
# Run this file until every check at the bottom prints [PASS]!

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
    # TODO: Validate nothing is missing (access keys directly) and build Document objects
    return []


# --- Task 2: Sliding-window word chunker with metadata ---
def chunk_words(
    doc: Document,
    chunk_size: int = 10,
    overlap: int = 3,
) -> list[Chunk]:
    """Split doc.text into overlapping word chunks while preserving metadata.

    Raise ValueError if chunk_size <= 0 or not (0 <= overlap < chunk_size).
    Each chunk_id should follow the format f"{doc.doc_id}#c{chunk_index}".
    """
    # TODO: Guard parameters, split words, step by (chunk_size - overlap), build Chunk objects
    return []


# --- Task 3: Index a list of documents into one flat chunk list ---
def build_chunk_corpus(
    docs: list[Document],
    chunk_size: int = 10,
    overlap: int = 3,
) -> list[Chunk]:
    """Chunk every document in order and return a single flat list of Chunks."""
    # TODO: Loop through docs and extend the result with chunk_words(...)
    return []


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
