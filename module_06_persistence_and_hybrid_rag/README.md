# Module 06: Persistence, Hybrid RAG & Grounded Citations

**Level:** Advanced  
**Prerequisites:** Modules 01–05  
**Zero external packages required** (`sqlite3`, `math`, `re`, `json` standard library)

## What You Will Learn

Basic "chunk -> embed -> prompt" RAG demos fail in production because they lose exact error codes, forget multi-turn state on crash, and hallucinate citations. This module builds enterprise-grade retrieval and durability from first principles:

1. **SQLite Checkpointing & Long-Term Agent Memory** ([Lesson 16](lessons/lesson_16_sqlite_checkpointing_and_memory/notes_16.md))
   - Using `sqlite3` with parameterized SQL and transactions to save/resume agent checkpoints across restarts.
2. **Document Chunking, Similarity & Hybrid Retrieval** ([Lesson 17](lessons/lesson_17_chunking_embeddings_and_hybrid_rag/notes_17.md))
   - Overlapping text chunking, TF/vector cosine similarity, keyword scoring, and **Reciprocal Rank Fusion (RRF)**.
3. **Grounding Checks & Citation Verification** ([Lesson 18](lessons/lesson_18_grounding_and_citation_verification/notes_18.md))
   - Parsing `[doc_id]` citations with regex and rejecting fabricated or unsupported claims before responding.

## Module Project

- **[Enterprise Policy & Runbook Copilot](project_hybrid_rag_copilot/README.md)**
  - Build a RAG copilot that chunks runbooks/policies, retrieves evidence via Hybrid Search (Keyword + Cosine + RRF), enforces citation verification against retrieved chunks, and checkpoints session history in SQLite.
