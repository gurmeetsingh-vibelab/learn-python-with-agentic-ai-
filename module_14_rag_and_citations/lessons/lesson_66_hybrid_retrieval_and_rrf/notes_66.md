# Lesson 66: Hybrid Retrieval & Reciprocal Rank Fusion (RRF)

**Lesson Goal:** Combine keyword search (BM25) and semantic vector search (cosine similarity) using Reciprocal Rank Fusion (`1 / (k + rank)`), deduplicate overlapping candidates, and return a transparent top-`k` ranking with per-retriever score breakdowns.  
**Estimated Time:** 30–35 minutes  
**Prerequisites:** Modules 01–13 (`dict.setdefault`, `enumerate(..., start=1)`, tuple sort keys, sets, dataclasses) & Lessons 63–65

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **Hybrid retrieval** | Running keyword (BM25) *and* vector search, then merging their results. | Asking both a detail-obsessed clerk and a big-picture advisor. | `fused = reciprocal_rank_fusion(b_hits, v_hits)` |
| **Incompatible score scales** | BM25 scores (`0..15+`) and cosine scores (`-1..1`) cannot be naively added. | Adding a movie's 4/5 stars directly to its \$120M box office. | Don't do `bm25 + cosine`! |
| **Rank-based fusion** | Merging lists by each item's *position* (`1st`, `2nd`, `3rd`) instead of raw score. | Combining two Olympic judges' leaderboards by place, not raw points. | `enumerate(hits, start=1)` |
| **RRF (Reciprocal Rank Fusion)** | Simple formula summing `1 / (k + rank)` across every retriever that found the item. | Giving consensus picks bonus points from both judges. | `score += 1.0 / (rrf_k + rank)` |
| `rrf_k` (default `60`) | Smoothing constant preventing rank #1 from crushing ranks #2–#5 too aggressively. | Cushioning the point drop between gold, silver, and bronze. | `1.0 / (60 + rank)` |
| **Deduplication** | Ensuring each `chunk_id` appears only once inside the merged top-`k` list. | Merging two guest lists without mailing someone two invites. | `if chunk_id in seen: continue` |
| **Score breakdown** | Recording `bm25_rank`, `vector_rank`, raw scores, and `rrf_score` on every hit. | Showing the scorecard so engineers can debug *why* a chunk won. | `FusedHit(chunk, rrf_score, ...)` |

---

## Part 1: Core Python — Step by Step

### 1.1 Why You Should Never Add Raw BM25 + Cosine Scores
Suppose chunk A has `bm25=8.4, cosine=0.1` and chunk B has `bm25=0.0, cosine=0.95`. If you naively compute `bm25 + cosine`, BM25's unbounded scale (`0` to `15+`) completely swamps cosine's tiny `[-1, 1]` range.

### 1.2 The Reciprocal Rank Fusion Formula
For each retriever $r$ where chunk $d$ appears at **1-based rank** $\text{rank}_r(d)$:

$$\text{RRF}(d) = \sum_{r} \frac{1}{k + \text{rank}_r(d)}$$

Using the industry-standard constant $k = 60$:

```python
print(round(1 / (60 + 1), 4), round(1 / (60 + 2), 4), round(1 / (60 + 1) + 1 / (60 + 2), 4))
print(round(1 / (60 + 1), 4) < round(1 / (60 + 2) + 1 / (60 + 1), 4))
```

**Exact output:**
```text
0.0164 0.0161 0.0325
True
```

Look how elegant that property is:
- A chunk ranked **#1 by only one retriever** gets `0.0164`.
- A chunk ranked **#2 by BM25 AND #1 by Vector** gets `0.0161 + 0.0164 = 0.0325`—almost **double** the score!
- **No tuning weights needed** to get strong, resilient defaults.

### 1.3 1-Based Ranking & Deduplication
Always pass `start=1` to `enumerate(..., start=1)` so the top result is rank `1`, never `0`. Also guard against duplicate IDs inside a single source list using a per-source `seen` set—otherwise one bad upstream retriever could double-vote for the same chunk!

### 1.4 Deterministic Sorting with Tie-Breakers
Floating-point RRF scores tie frequently (for example, `bm25_rank=1` alone ties `vector_rank=1` alone at `0.01639...`). Sort by descending RRF score, then alphabetically by `chunk_id` so results are reproducible across runs:

```python
fused.sort(key=lambda h: (-h.rrf_score, h.chunk.chunk_id))
```

The minus sign `-h.rrf_score` sorts numbers high-to-low while keeping `h.chunk.chunk_id` alphabetical (low-to-high).

---

## Part 2: Agentic AI Connection

Look at the real blind spots of single-retriever RAG in production:

| Query Type | BM25 Only | Vector Only | Hybrid RRF |
| :--- | :--- | :--- | :--- |
| `"How do I get my money back for a large charge?"` | Misses completely (`[]`) | Finds `POL-104#c0` #1 | **Promotes `POL-104#c0` #1** (`0.0164`) |
| `"E503-AUTH timeout"` | Finds `RB-AUTH#c0` #1 | Ranks `RB-AUTH#c0` #1, `RB-AUTH#c1` #2 | **Double-consensus #1** (`0.0328`) |
| `"stolen laptop token revoke"` | Finds `POL-301#c0` #1 | Finds `POL-301#c0` #1 | **Double-consensus #1** (`0.0328`) |

In production, teams almost universally start with Hybrid RAG (BM25 + Dense Vectors + RRF) because:
- It handles **both** ticket IDs/error codes (`E503-AUTH`, `POL-104`) and natural-language paraphrases (`"money back"`).
- Recording `(bm25_rank, vec_rank)` makes offline evaluation easy: if a golden query fails, you immediately know *which* retriever missed it.

---

## Part 3: Line-by-Line Walkthrough of `example_66.py`

1. **`Chunk` & `FusedHit` dataclasses (lines 32–45):** `FusedHit` carries the original `Chunk`, combined `rrf_score`, optional `bm25_rank`/`vector_rank` (`int | None`), and raw scores for full transparency.
2. **`tokenize` & `bm25_search` (lines 48–82):** Reuses the Lesson 64 hyphen-preserving tokenizer and smoothed BM25 scorer.
3. **`_embed`, `_cosine`, & `vector_search` (lines 85–117):** Reuses the Lesson 65 concept + blake2b char-trigram embedder and zero-safe cosine similarity, dropping `score <= 0.0`.
4. **`reciprocal_rank_fusion(...)` (lines 120–172):** Builds a `by_id` accumulator dict keyed by `chunk.chunk_id`, adds `1.0 / (rrf_k + rank)` for each BM25 hit (lines 130–145) and each vector hit (lines 147–162), converts entries to `FusedHit` objects, sorts by `(-h.rrf_score, h.chunk.chunk_id)`, and slices `[:top_k]`.
5. **`main()` (lines 176–202):** Runs three queries (paraphrase, exact error code, mixed keywords) and prints BM25 top hits, vector top hits, and the fused Hybrid RRF ranking side by side.

**Verified output from `example_66.py`:**
```text
Query: 'How do I get my money back for a large charge?'
  BM25 top:   []
  Vector top: [('POL-104#c0', 0.469), ('RB-AUTH#c1', 0.127)]
  Hybrid RRF:
    rrf=0.0164 [POL-104#c0] (bm25_rank=None, vec_rank=1)
    rrf=0.0161 [RB-AUTH#c1] (bm25_rank=None, vec_rank=2)

Query: 'E503-AUTH timeout'
  BM25 top:   [('RB-AUTH#c0', 1.184)]
  Vector top: [('RB-AUTH#c0', 0.952), ('RB-AUTH#c1', 0.833)]
  Hybrid RRF:
    rrf=0.0328 [RB-AUTH#c0] (bm25_rank=1, vec_rank=1)
    rrf=0.0161 [RB-AUTH#c1] (bm25_rank=None, vec_rank=2)

Query: 'stolen laptop token revoke'
  BM25 top:   [('POL-301#c0', 3.802)]
  Vector top: [('POL-301#c0', 0.945), ('RB-AUTH#c0', 0.356)]
  Hybrid RRF:
    rrf=0.0328 [POL-301#c0] (bm25_rank=1, vec_rank=1)
    rrf=0.0161 [RB-AUTH#c0] (bm25_rank=None, vec_rank=2)
```

Notice how `bm25_rank=None` clearly communicates "not found by BM25, rescued by vector search," while `rrf=0.0328` clearly shows **both** retrievers agreed on rank #1!

---

## Part 4: Common Errors & Fixes

All four outputs below were reproduced verbatim on Python 3.12.16:

### 1. Allowing `k=0` and 0-based `rank=0` in `1 / (k + rank)`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
ZeroDivisionError: float division by zero
```
**Fix:** Always iterate with `enumerate(hits, start=1)` and validate `rank >= 1` and `k >= 0`.

### 2. Indexing `scores[chunk_id]` without `.get()` or `.setdefault()`
```text
Traceback (most recent call last):
  File "<string>", line 2, in <module>
KeyError: 'RB-AUTH#c0'
```
**Fix:** Use `scores.get(chunk_id, 0.0) + rrf_term(rank, k)` or `dict.setdefault(...)` when merging unseen chunk IDs from the second list.

### 3. Sorting custom `FusedHit` objects without a `key=` function
```text
Traceback (most recent call last):
  File "<string>", line 2, in <module>
TypeError: '<' not supported between instances of 'H' and 'H'
```
**Fix:** Always pass an explicit sort key: `fused.sort(key=lambda h: (-h.rrf_score, h.chunk.chunk_id))`.

### 4. Trying to deduplicate hit dicts using a `set`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
TypeError: unhashable type: 'dict'
```
**Fix:** Deduplicate by the hashable string key `chunk.chunk_id` (`seen: set[str] = set()`), never by mutable `dict` objects.

---

## Part 5: Quick Check Quiz & Mini Challenge

1. **Why is RRF better than adding `bm25_score + cosine_score` directly?**
   <details><summary>Show Answer</summary>BM25 scores are unbounded (often <code>1–15+</code>) while cosine scores stay in <code>[-1, 1]</code>, so raw addition lets BM25 dominate. RRF uses rank positions only, making scales comparable automatically.</details>

2. **What is the RRF score of a chunk ranked #1 by BM25 and #2 by vector search with `k=60`?**
   <details><summary>Show Answer</summary><code>1/(60+1) + 1/(60+2) = 1/61 + 1/62 ≈ 0.0325</code>.</details>

3. **Why should we deduplicate within each individual retriever's ranked list before summing?**
   <details><summary>Show Answer</summary>If a single retriever emits the same <code>chunk_id</code> twice, it would unfairly add two RRF terms and inflate its rank.</details>

4. **Why include a secondary tie-breaker (`h.chunk.chunk_id`) in `sort(key=...)`?**
   <details><summary>Show Answer</summary>Single-retriever #1 hits produce identical RRF scores; a deterministic secondary key guarantees repeatable ordering across runs and tests.</details>

5. **What extra value do `bm25_rank` and `vector_rank` provide beyond `rrf_score`?**
   <details><summary>Show Answer</summary>Debugging and observability: engineers can instantly see whether a chunk won via consensus, exact keyword rescue, or semantic rescue.</details>

### Mini Extension Challenge
Add optional retriever weights (`bm25_weight: float = 1.0`, `vector_weight: float = 1.0`) to `reciprocal_rank_fusion()` in `example_66.py` so ops teams running error-code triage can tilt RRF slightly toward BM25 (`bm25_weight=1.5`) without losing vector recall.

---

## Run Commands

Run from the repository root (`learn-python-with-agentic-ai-`):

```bash
python3 module_14_rag_and_citations/lessons/lesson_66_hybrid_retrieval_and_rrf/example_66.py
python3 module_14_rag_and_citations/lessons/lesson_66_hybrid_retrieval_and_rrf/exercise_66.py
python3 module_14_rag_and_citations/lessons/lesson_66_hybrid_retrieval_and_rrf/solution_66.py
```
