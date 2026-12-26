# Project: Enterprise Policy & Runbook Copilot (Hybrid RAG + Citations)

A complete, zero-dependency **Hybrid RAG & Citation Guard** built strictly with Python's standard library. It integrates every concept from Module 14 (Lessons 63–67) into a testable, auditable policy & incident-runbook copilot.

---

## Architecture

```text
Documents (POL-*, RB-*)
        │
        ▼  chunk_corpus(chunk_size, overlap)
Overlapping Chunks (doc_id, title, section, chunk_index)
        │
        ├──────────────────────────┐
        ▼                          ▼
  BM25Index              ConceptEmbeddingAdapter
  (exact IDs, terms)     (concepts + char 3-grams, cosine)
        │                          │
        └────────────┬─────────────┘
                     ▼  Reciprocal Rank Fusion: 1 / (k + rank)
              HybridRAGRetriever (deduplicated top-k + section filter)
                     │
                     ▼  synthesizer(question, hits)
               Draft Answer with [chunk_id] citations
                     │
                     ▼  CitationVerifier (IDs + word overlap + numbers)
         Grounded Answer  OR  SAFE_REFUSAL
```

---

## Files

- [`rag_copilot.py`](rag_copilot.py) — Full pipeline: `Document`, `Chunk`, `chunk_document`, `chunk_corpus`, `BM25Index`, `ConceptEmbeddingAdapter`, `cosine_similarity`, `HybridRAGRetriever`, `extract_citations`, `CitationVerifier`, `PolicyCopilot`, and a 7-document enterprise knowledge base (`POL-101`, `POL-104`, `POL-202`, `POL-301`, `RB-AUTH`, `RB-BILL`, `RB-DB`).
- [`test_rag_copilot.py`](test_rag_copilot.py) — 10-test `unittest` suite covering chunk overlap & validation, hyphenated error-code tokenization, BM25 exact retrieval, cosine zero-vector & mismatch guards, deterministic paraphrase matching, Hybrid RRF + section filtering + deduplication, citation extraction, numeric & fake-citation blocking, and end-to-end safe refusal.

---

## Run Commands

Run from the repository root (`learn-python-with-agentic-ai-`):

```bash
python3 module_14_rag_and_citations/project_hybrid_rag_copilot/rag_copilot.py
python3 -m unittest discover -s module_14_rag_and_citations/project_hybrid_rag_copilot -p "test_*.py" -v
```

---

## Swapping in Real Components

Because `ConceptEmbeddingAdapter` exposes `.embed(text: str) -> list[float]` and `PolicyCopilot` accepts any `synthesizer(question, hits) -> str`, you can later plug in a live embedding endpoint and LLM client from Module 11/12 while keeping the chunker, RRF fusion, and deterministic `CitationVerifier` unchanged.
