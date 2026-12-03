# Lesson 17: Core Python — Document Chunking, Cosine Similarity & Hybrid RAG

---

## Part 1: Core Python — Sliding Windows, Dictionaries & Vector Math

### 1. Sliding Text Chunking with Overlap
Long documents do not fit well into a single retrieval unit. Splitting text into overlapping word chunks ensures sentences split across a boundary still keep context:

```python
words = "A B C D E F".split()
# size=4, overlap=1 -> step = size - overlap = 3
# Chunk 1: ["A", "B", "C", "D"]
# Chunk 2: ["D", "E", "F"]
```

### 2. Cosine Similarity (Pure Python Math)
Given two numeric vectors `v1` and `v2` (lists of floats or term counts), **cosine similarity** measures how closely they point in the same direction (`0.0` = unrelated, `1.0` = identical direction):

$$\text{cosine}(a, b) = \frac{\sum_i a_i b_i}{\sqrt{\sum_i a_i^2} \cdot \sqrt{\sum_i b_i^2}}$$

In pure Python using `zip()` and `math.sqrt()`:
```python
import math

def cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (norm_a * norm_b)
```

---

## Part 2: Why This Matters in Agentic AI

Naive **vector-only RAG** often fails in enterprise environments:
- Vector embeddings capture meaning (*"slow checkout"* <-> *"high latency"*),
- **Keyword / BM25 search** catches exact error codes (`"ERR_402"`, `"CVE-2025-11"`) or invoice IDs that dense vectors blur!

Production RAG combines **both** using **Reciprocal Rank Fusion (RRF)**:
For each document ranked at position `rank` (1-based) in a retriever list:
$$\text{RRF}(d) = \sum_{r \in \text{retrievers}} \frac{1}{k + \text{rank}_r(d)}$$
(typically $k = 60$). Documents ranked highly by *both* keyword and vector search rise cleanly to the top—without needing to normalize incompatible raw scores!

---

## Part 3: Walkthrough of `example_17.py`

In [example_17.py](example_17.py):
1. **Part A (Simple Basics):** Demonstrates `chunk_text(text, chunk_size=5, overlap=2)` and `cosine_similarity([1, 1, 0], [1, 1, 0])`.
2. **Part B (Hybrid Search with Reciprocal Rank Fusion):**
   - Builds a tiny vocabulary vector space over 3 documents.
   - Scores documents via both **keyword overlap** and **TF vector cosine similarity**.
   - Fuses both rankings with `reciprocal_rank_fusion(...)` to retrieve the best match for `"ERR_503 checkout latency"`.

---

## Part 4: Guide for `exercise_17.py`

Open [exercise_17.py](exercise_17.py) and implement:
1. `chunk_words(text, chunk_size, overlap)`:
   - Split `text.split()` into words.
   - Step forward by `step = chunk_size - overlap` (`if chunk_size <= overlap: raise ValueError(...)`).
   - Stop once the slice reaches the end so you don't emit redundant trailing mini-slices.
2. `reciprocal_rank_fusion(ranked_lists, k=60)`:
   - For each ranked list of doc IDs and each `(rank, doc_id)` starting at `rank = 1`, add `1.0 / (k + rank)` into `scores[doc_id]`.
   - Return doc IDs sorted by score descending.

Run `example_17.py` and `exercise_17.py`:
```bash
python module_06_persistence_and_hybrid_rag/lessons/lesson_17_chunking_embeddings_and_hybrid_rag/example_17.py
python module_06_persistence_and_hybrid_rag/lessons/lesson_17_chunking_embeddings_and_hybrid_rag/exercise_17.py
```

---

## Common Pitfalls

1. **`overlap >= chunk_size` in a chunker:** Makes `step <= 0`, causing an infinite loop! Always validate `0 <= overlap < chunk_size`.
2. **Zero-vector division in cosine similarity:** If a query has no known vocabulary words, `norm_a == 0.0`. Guard against `ZeroDivisionError` by returning `0.0`.

### Quick Check Questions
1. Why is Hybrid Search (Keyword + Vector) stronger than Vector-only RAG for error codes and IDs?
2. Why does Reciprocal Rank Fusion (RRF) work without normalizing raw BM25 and cosine scores?
3. What happens if `overlap >= chunk_size` when computing the loop step?
