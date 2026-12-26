# Module 14 — Hybrid RAG & Citations

Welcome to **Module 14**, where you build a complete **Hybrid Retrieval-Augmented Generation (RAG) & Citation Verification** pipeline from scratch using **100% Python standard library**—zero external packages, zero black-box frameworks. By the end of this module, you will know exactly how production enterprise copilots chunk runbooks, combine BM25 and semantic vectors with Reciprocal Rank Fusion (RRF), verify every citation, and refuse safely when evidence is missing.

---

## Learning Goals

By the end of this module, you will be able to:

1. Model source records with frozen `Document` and `Chunk` dataclasses, slice overlapping word/character windows, and preserve `doc_id`, `section`, and `chunk_index` provenance.
2. Tokenize text without breaking hyphenated IDs (`E503-AUTH`, `POL-104`), filter stop words, count term frequencies with `Counter`, and implement smoothed IDF & BM25 scoring with `math.log`.
3. Build a deterministic pure-Python embedding adapter, compute dot product, magnitude (`math.sqrt`), and zero-safe cosine similarity, and retrieve paraphrased policy matches.
4. Fuse BM25 and vector rankings with **Reciprocal Rank Fusion** (`1 / (k + rank)`), deduplicate candidate chunks, and expose per-retriever score breakdowns.
5. Use `import re` (raw strings, `re.findall`, capture groups, `re.split`) to extract `[doc_id]` / `[chunk_id]` citations, verify claims and numbers against retrieved chunks, score faithfulness, and trigger safe refusals on hallucinations.

---

## Prerequisites

- **Modules 01–13** completed (dataclasses, dicts, sets, `Counter`, `math`, list slicing, sorting keys, error handling, `unittest`, and typed interfaces).
- **Python Version:** Python **3.11+** (verified on Python **3.12.16**).
- **Zero Dependencies:** 100% Python standard library. Every example, exercise, solution, and unit test runs locally in milliseconds.

---

## Lessons

| Lesson | Folder | Core Python Concepts | Agentic AI Tie-In |
| :---: | :--- | :--- | :--- |
| **63** | [`lessons/lesson_63_document_loading_and_chunking`](lessons/lesson_63_document_loading_and_chunking/notes_63.md) | `Document` & `Chunk` frozen dataclasses, sliding-window word/char chunking, `overlap`, guards, metadata preservation | Preparing enterprise policies & runbooks for RAG without splitting facts |
| **64** | [`lessons/lesson_64_keyword_search_tfidf_bm25`](lessons/lesson_64_keyword_search_tfidf_bm25/notes_64.md) | Regex tokenization, stop words, `Counter` term freq, DF via `set`, smoothed IDF & simplified BM25 (`math.log`) | Exact retrieval for error codes (`E503-AUTH`), policy IDs (`POL-104`), and service names |
| **65** | [`lessons/lesson_65_embeddings_and_cosine_similarity`](lessons/lesson_65_embeddings_and_cosine_similarity/notes_65.md) | Vector intuition, deterministic concept + `blake2b` char-3gram adapter, dot product, `math.sqrt`, cosine similarity, zero-vector guard | Semantic matching when users phrase questions differently from policy text |
| **66** | [`lessons/lesson_66_hybrid_retrieval_and_rrf`](lessons/lesson_66_hybrid_retrieval_and_rrf/notes_66.md) | Incompatible score scales, Reciprocal Rank Fusion (`1 / (k + rank)`), deduplication, deterministic tie-breakers, score breakdown | Production-grade Hybrid RAG combining lexical & semantic strengths |
| **67** | [`lessons/lesson_67_grounding_and_citation_verification`](lessons/lesson_67_grounding_and_citation_verification/notes_67.md) | `import re`, raw strings `r"..."`, `re.findall`, capture groups, `re.split`, numeric subset checks, faithfulness score | Blocking hallucinated numbers, fake `[POL-999]` IDs, and uncited claims before answers reach users |

---

## Module Project

- **[`project_hybrid_rag_copilot/`](project_hybrid_rag_copilot/README.md)** — *Enterprise Policy & Runbook Copilot with Hybrid RAG & Citation Guard*
  - Combines overlapping chunking, hyphen-preserving BM25, signed-trigram + concept-group embedding adapter (`ConceptEmbeddingAdapter`), RRF `HybridRAGRetriever` with section filtering, extractive sentence-cited synthesizer, `CitationVerifier`, and `SAFE_REFUSAL`.
  - Ships with a 7-document enterprise policy & runbook corpus (`POL-101`, `POL-104`, `POL-202`, `POL-301`, `RB-AUTH`, `RB-BILL`, `RB-DB`) and a 10-test `unittest` suite.

---

## Run Commands

Run these from the repository root (`learn-python-with-agentic-ai-`):

### Lesson 63 — Document Loading & Chunking
```bash
python3 module_14_rag_and_citations/lessons/lesson_63_document_loading_and_chunking/example_63.py
python3 module_14_rag_and_citations/lessons/lesson_63_document_loading_and_chunking/exercise_63.py
python3 module_14_rag_and_citations/lessons/lesson_63_document_loading_and_chunking/solution_63.py
```

### Lesson 64 — Keyword Search (TF-IDF & BM25)
```bash
python3 module_14_rag_and_citations/lessons/lesson_64_keyword_search_tfidf_bm25/example_64.py
python3 module_14_rag_and_citations/lessons/lesson_64_keyword_search_tfidf_bm25/exercise_64.py
python3 module_14_rag_and_citations/lessons/lesson_64_keyword_search_tfidf_bm25/solution_64.py
```

### Lesson 65 — Embeddings & Cosine Similarity
```bash
python3 module_14_rag_and_citations/lessons/lesson_65_embeddings_and_cosine_similarity/example_65.py
python3 module_14_rag_and_citations/lessons/lesson_65_embeddings_and_cosine_similarity/exercise_65.py
python3 module_14_rag_and_citations/lessons/lesson_65_embeddings_and_cosine_similarity/solution_65.py
```

### Lesson 66 — Hybrid Retrieval & RRF
```bash
python3 module_14_rag_and_citations/lessons/lesson_66_hybrid_retrieval_and_rrf/example_66.py
python3 module_14_rag_and_citations/lessons/lesson_66_hybrid_retrieval_and_rrf/exercise_66.py
python3 module_14_rag_and_citations/lessons/lesson_66_hybrid_retrieval_and_rrf/solution_66.py
```

### Lesson 67 — Grounding & Citation Verification
```bash
python3 module_14_rag_and_citations/lessons/lesson_67_grounding_and_citation_verification/example_67.py
python3 module_14_rag_and_citations/lessons/lesson_67_grounding_and_citation_verification/exercise_67.py
python3 module_14_rag_and_citations/lessons/lesson_67_grounding_and_citation_verification/solution_67.py
```

### Module Project — Enterprise Policy & Runbook Copilot
```bash
python3 module_14_rag_and_citations/project_hybrid_rag_copilot/rag_copilot.py
python3 -m unittest discover -s module_14_rag_and_citations/project_hybrid_rag_copilot -p "test_*.py" -v
```
