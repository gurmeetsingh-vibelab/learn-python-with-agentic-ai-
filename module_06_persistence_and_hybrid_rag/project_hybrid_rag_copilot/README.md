# Module 06 Project: Enterprise Policy & Runbook Copilot

---

## Problem Statement & What We Are Building

Basic "chunk $\rightarrow$ embed $\rightarrow$ prompt" RAG prototypes break down in enterprise environments for three reasons:
1. **Lost exact identifiers:** Vector-only search blurs rare error codes (`ERR_503`), service names (`checkout-api`), and policy thresholds.
2. **Hallucinated or ungrounded citations:** Unguarded LLMs can omit citations, invent fake `[doc_999]` IDs, or attach a real chunk ID to an unrelated claim.
3. **Ephemeral session state:** In-memory conversation logs vanish whenever a worker restarts or crashes.

In this project, we build **`PolicyCopilot`** ([rag_copilot.py](rag_copilot.py))—a zero-dependency, production-patterned **Enterprise Policy & Runbook Copilot** that combines all three lessons from Module 06:
- **Overlapping Document Chunker** (`chunk_document` $\rightarrow$ `DocChunk`)
- **Hybrid Retriever** (`HybridRetriever`: exact keyword overlap + bag-of-words TF cosine similarity fused via **Reciprocal Rank Fusion**)
- **Deterministic Citation Verifier Gate** (`verify_citations`: blocks uncited, fabricated, or ungrounded answers before returning them)
- **Durable SQLite Session Store** (`SQLiteSessionStore`: persists verified Q&A turns per `thread_id` across process restarts)

---

## Architecture Diagram

```text
  Policy & Runbook Docs
           │
           ▼
   chunk_document()  ──►  list[DocChunk]  (e.g., refund_policy_0, outage_runbook_0)
           │
           ▼
   HybridRetriever.search(query, top_k=2)
     ├──► Keyword Overlap Ranking (exact tokens like ERR_503) ──┐
     └──► TF Cosine Similarity Ranking (shared vocabulary)    ──┼──► RRF 1/(60+rank) ──► Top-K DocChunks
                                                                                                │
                                                                                                ▼
  User Question ──► PolicyCopilot.ask(thread_id, question) ──► Answer Generator (draft) ───────►│
                                                                                                ▼
                                                                           verify_citations(draft, retrieved)
                                                                            ├── FAIL ──► Blocked (not saved)
                                                                            └── PASS ──► SQLiteSessionStore.save_turn()
                                                                                         (persisted in session_turns)
```

---

## Component Specifications

### 1. `DocChunk` & `chunk_document(doc_id, text, chunk_size=18, overlap=4)`
- Splits `text` on whitespace into overlapping windows of up to `chunk_size` words, advancing by `step = chunk_size - overlap`.
- Validates `0 <= overlap < chunk_size` (raising `ValueError` otherwise).
- Emits `DocChunk(chunk_id=f"{doc_id}_{idx}", source=doc_id, text=piece)`.

### 2. `HybridRetriever`
- **`__init__(chunks)`**: Indexes chunks by `chunk_id`, pre-tokenizes each chunk (`[a-z0-9_]+` lowercase), and builds a sorted shared vocabulary `self._vocab`.
- **`search(query, top_k=2)`**:
  - Computes **keyword ranking** by counting unique query tokens present in each chunk.
  - Computes **TF cosine ranking** using `_to_vec()` and `cosine_similarity(a, b)` (with zero-norm guard).
  - Merges both ranked lists using **Reciprocal Rank Fusion** (`1.0 / (60 + rank)` with `enumerate(..., start=1)`) and returns the top `top_k` `DocChunk` objects.

### 3. `verify_citations(answer, retrieved)`
- **Gate 1 (Presence):** Extracts `[chunk_id]` tags with `CITATION_RE = re.compile(r"\[([a-zA-Z0-9_]+)\]")`; rejects if empty (`"Missing citations"`).
- **Gate 2 (Membership):** Computes `set(cited) - set(by_id.keys())`; rejects any unknown/fabricated IDs (`"Fabricated citations: [...]"`).
- **Gate 3 (Lexical Grounding):** Extracts 4+ character words from cited chunks and the answer (minus `set(cited)`) and requires `len(answer_words & evidence_words) >= 2`.

### 4. `SQLiteSessionStore`
- Opens `sqlite3.connect(db_path)` and creates `session_turns(id INTEGER PRIMARY KEY AUTOINCREMENT, thread_id TEXT NOT NULL, question TEXT NOT NULL, answer TEXT NOT NULL, citations_json TEXT NOT NULL)`.
- **`save_turn(...)`**: Inserts a verified turn inside `with self._conn:` using `?` placeholders and `json.dumps(citations)`.
- **`load_turns(thread_id)`**: Queries turns ordered by `id ASC` and reconstructs `citations` with `json.loads(...)`.
- **`close()`**: Closes `self._conn` cleanly to release OS file locks.

---

## Expected Outcome (Sample Output)

Running `rag_copilot.py` produces:

```text
Q1: {'verified': True, 'answer': 'Based on policy/runbook evidence: When ERR_503 occurs on checkout-api, inspect database connection pool saturation and restart edge workers. [outage_runbook_0]', 'citations': ['outage_runbook_0']}
Q2: {'verified': True, 'answer': 'Based on policy/runbook evidence: Standard refunds under $100 are auto-approved within 14 days. Enterprise refunds over $100 require finance approval. [refund_policy_0]', 'citations': ['refund_policy_0']}
Persisted SQLite turns: 2
```

---

## How to Run & Verify

### Run the Copilot Demo
```bash
python module_06_persistence_and_hybrid_rag/project_hybrid_rag_copilot/rag_copilot.py
```

### Run the Unit Test Suite
```bash
python -m unittest discover -s module_06_persistence_and_hybrid_rag/project_hybrid_rag_copilot -p "test_*.py" -v
```

---

## Extension Challenges

1. **Self-Correction Retry Loop:** In `PolicyCopilot.ask()`, when `verify_citations()` returns `False`, pass the `reason` back to `answer_generator` for one retry before returning `"Blocked by citation verifier."`.
2. **BM25 / IDF Weighting:** Upgrade `HybridRetriever` from raw term counts to TF-IDF so rare terms like `err_503` carry higher weight than common words like `policy`.
3. **Checkpoint Step Counter:** Extend `SQLiteSessionStore` with a `step` column and `load_latest(thread_id)` method so multi-step agent state can resume mid-workflow.
4. **Real LLM Generator:** Plug in an OpenAI or Gemini `answer_generator(question, chunks)` callback into `PolicyCopilot` and watch `verify_citations()` guard real model outputs.
