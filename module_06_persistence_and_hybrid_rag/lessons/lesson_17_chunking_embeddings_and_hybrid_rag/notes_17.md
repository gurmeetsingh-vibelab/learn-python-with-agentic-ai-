# Lesson 17: Document Chunking, Cosine Similarity & Hybrid RAG

---

## Part 1: Core Python — Sliding Chunks, Vector Math & Rank Fusion

### 1.1 Sliding-Window Text Chunking with Overlap
Suppose a 50-page policy PDF is split into small searchable chunks. If you slice cleanly with **zero overlap** (`[0:100]`, `[100:200]`), a sentence sitting right on word 98–103 gets chopped in half!
Adding **overlap** (e.g., `chunk_size=100`, `overlap=20`, so `step = 100 - 20 = 80`) keeps boundary sentences intact across adjacent chunks:

```python
words = ["w0", "w1", "w2", "w3", "w4", "w5"]
# chunk_size=4, overlap=1 -> step=3
# start=0 -> ["w0", "w1", "w2", "w3"]
# start=3 -> ["w3", "w4", "w5"]  <-- reaches len(words), break!
```
Notice why we check `if start + chunk_size >= len(words): break`: without it, if `len(words)` is 5 and `step=3`, the next iteration at `start=3` gives `["w3", "w4"]` (fine) and if `start=6` stops, great—or if `len(words)=4`, `start=0` covers all 4 words so we don't emit a redundant trailing slice starting at `start=3` containing only `["w3"]`!

### 1.2 Representing Text as Numeric Vectors & Cosine Similarity
Once text is tokenized into words (`re.findall(r"[a-z0-9_]+", text.lower())`), we can turn any text into a list of word counts over a shared vocabulary (`vocab = ["api", "error", "refund"]`):
- `"api error"` -> `[1.0, 1.0, 0.0]`
- `"api"` -> `[1.0, 0.0, 0.0]`

**Cosine similarity** measures the angle between two vectors regardless of document length (`0.0` = no overlap, `1.0` = identical direction):
$$\text{cosine}(a, b) = \frac{\sum_i a_i b_i}{\sqrt{\sum_i a_i^2} \cdot \sqrt{\sum_i b_i^2}}$$

Using `zip(a, b)` (pairs matching elements `a[i], b[i]`) and `math.sqrt()`:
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

### 1.3 Combining Rankings with Reciprocal Rank Fusion (RRF)
Suppose Retriever A gives raw scores `[0, 14]` (keyword hits) and Retriever B gives `[0.0, 1.0]` (cosine similarity). Adding raw scores directly is broken because scale `14` swamps scale `0.8`!
**RRF** ignores raw scores and uses only **rank position** (`1st, 2nd, 3rd...`):
$$\text{RRF}(d) = \sum_{r} \frac{1}{k + \text{rank}_r(d)}$$
With $k = 60$, a doc ranked `#1` gets `1/61 = 0.01639`, `#2` gets `1/62 = 0.01613`, and documents ranked highly in **both** retrievers sum together and win!

---

## Part 2: Why This Matters in Agentic AI

Naive RAG (*chunk -> embed -> cosine top-k*) fails routinely on technical/enterprise data:
- Dense embeddings understand concepts (*"slow payments"* <-> *"checkout latency"*),
- **Keyword / BM25 search** nails exact identifiers (`"ERR_503"`, `"INV-9921"`, `"CVE-2025-114"`) that semantic embeddings often smudge!

Enterprise RAG combines **both** (Hybrid Search + RRF), and in production you can swap our pure-Python TF vector step for dense embeddings (`text-embedding-004` / OpenAI embeddings) and `sqlite-vec` / `pgvector` / `Qdrant` with the exact same RRF fusion pattern.

---

## Part 3: Walkthrough of `example_17.py`

In [example_17.py](example_17.py):
1. **Part A (`Simple Chunking & Cosine Basics`):** Chunks `"one two three four five six seven"` (`size=4, overlap=1`) into `['one two three four', 'four five six seven']`, and computes cosine similarity `0.707` between `[1, 1, 0]` and `[1, 0, 0]`.
2. **Part B (`Hybrid RAG Retrieval`):**
   - Tokenizes 3 sample docs (`doc_1`, `doc_2`, `doc_3`) and query `"ERR_503 checkout latency"`.
   - Builds `keyword_ranked` (unique query token matches) and `vector_ranked` (bag-of-words cosine similarity).
   - Merges both rankings via `reciprocal_rank_fusion(...)` and outputs the top fused chunks with RRF scores.

---

## Part 4: Guide for `exercise_17.py`

In [exercise_17.py](exercise_17.py), implement two functions:

1. **`chunk_words(text, chunk_size, overlap)`**
   - Validate `0 <= overlap < chunk_size` (else `raise ValueError`).
   - Return `[]` if `not text.split()`.
   - Iterate `range(0, len(words), chunk_size - overlap)`, slice `words[start : start + chunk_size]`, append `" ".join(piece)`, and `break` when `start + chunk_size >= len(words)`.

2. **`reciprocal_rank_fusion(ranked_lists, k=60)`**
   - Accumulate `scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank)` (`rank` starts at `1`).
   - Sort `(doc_id, score)` pairs by `(-score, doc_id)` so higher scores come first and ties break deterministically, then return `[doc_id for doc_id, _ in ...]`.

Run both files:
```bash
python module_06_persistence_and_hybrid_rag/lessons/lesson_17_chunking_embeddings_and_hybrid_rag/example_17.py
python module_06_persistence_and_hybrid_rag/lessons/lesson_17_chunking_embeddings_and_hybrid_rag/exercise_17.py
```

---

## Common Pitfalls

1. **Allowing `overlap >= chunk_size`:** Makes `step = chunk_size - overlap <= 0`, causing `range()` to raise `ValueError` or loop endlessly!
2. **Not guarding zero vectors in `cosine_similarity`:** Dividing by `0.0` crashes with `ZeroDivisionError` when a query shares zero vocabulary words.
3. **Adding unnormalized raw BM25 + cosine scores directly:** Always rank-fuse with RRF (or normalize both scales first).

### Quick Check Questions
1. Why must `overlap` always be strictly smaller than `chunk_size`? *(Answer: Otherwise `step = chunk_size - overlap` is zero or negative and the chunker never advances.)*
2. Why does Hybrid Search outperform Vector-only RAG on error codes and part numbers? *(Answer: Exact keyword search catches rare/exact tokens like `ERR_503` that dense vectors blur.)*
3. Why does RRF use `1 / (k + rank)` instead of raw retriever scores? *(Answer: Different retrievers output incompatible score scales; ranks are always comparable.)*
