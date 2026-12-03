# Module 06 Project: Enterprise Policy & Runbook Copilot

## Goal
Combine **SQLite Checkpointing**, **Hybrid RAG (Keyword + Cosine + Reciprocal Rank Fusion)**, and **Citation Grounding Verification** into an Enterprise Copilot:
1. **Overlapping Chunking:** Indexes policy/runbook documents into clean chunk IDs (`policy_0`, `runbook_1`, ...).
2. **Hybrid Retrieval:** Combines exact keyword token matching with TF cosine similarity via RRF so queries find both exact error codes (`ERR_503`) and descriptive concepts.
3. **Citation Verifier:** Rejects uncited or fabricated `[chunk_id]` answers and verifies evidence overlap against retrieved chunks.
4. **SQLite Session History:** Saves every question/answer turn by `thread_id` in SQLite so conversations survive restarts.

## Run the Project
```bash
python module_06_persistence_and_hybrid_rag/project_hybrid_rag_copilot/rag_copilot.py
```

## Run the Tests
```bash
python -m unittest discover -s module_06_persistence_and_hybrid_rag/project_hybrid_rag_copilot -p "test_*.py" -v
```
