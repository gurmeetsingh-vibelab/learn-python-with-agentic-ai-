# Lesson 17: Document Chunking, Cosine Similarity & Hybrid RAG

---

## Glossary: Key Terms Used in This Lesson (With Explanations & Examples)

| Term | Plain-English Explanation | Concrete Example |
| :--- | :--- | :--- |
| **Chunking with Overlap** | Splitting long text into fixed-size word windows where adjacent chunks repeat `overlap` boundary words so sentences aren't sliced in half. | `chunk_text("one two three four five", 4, 1)` -> `["one two three four", "four five"]` |
| **`str.split()` & `" ".join()`** | `.split()` breaks text on whitespace into a `list[str]` of words; `" ".join(words)` glues a list of words back into one string with spaces. | `" ".join("a b c".split()[:2])` -> `"a b"` |
| **List Slicing `[start : end]`** | Extracts elements from index `start` up to (not including) `end`, safely capping at the end of the list without crashing. | `words[3 : 7]` -> `["four", "five", "six", "seven"]` |
| **`ValueError` Validation Guard** | Raising `ValueError` immediately when inputs break an invariant (like `overlap >= chunk_size`) instead of looping forever. | `if overlap < 0 or overlap >= chunk_size: raise ValueError(...)` |
| **`re.findall()`** | Finds every non-overlapping substring matching a regex pattern and returns them as a `list[str]`. | `re.findall(r"[a-z0-9_]+", "ERR_503 timeout")` -> `["err_503", "timeout"]` |
| **`zip(a, b)`** | Pairs corresponding elements from two lists `(a[0], b[0]), (a[1], b[1]), ...` so you can process matching positions together. | `list(zip([1, 2], [3, 4]))` -> `[(1, 3), (2, 4)]` |
| **Generator Expression** | A memory-light `(expr for item in seq)` loop inside `sum(...)` that computes values one by one without building a temporary list. | `sum(x * y for x, y in zip(a, b))` |
| **Dot Product** | Sum of element-by-element products across two equal-length vectors (`a[0]*b[0] + a[1]*b[1] + ...`). Larger when both vectors share high values in the same dimensions. | `[1, 1, 0] · [1, 0, 0] = 1*1 + 1*0 + 0*0 = 1` |
| **`math.sqrt()`** | Computes the square root of a number; used here to calculate a vector's Euclidean length (L2 norm): $\sqrt{\sum x_i^2}$. | `math.sqrt(1*1 + 1*1)` -> `1.4142...` |
| **Cosine Similarity** | Measures the angle between two vectors regardless of document length (`dot / (norm_a * norm_b)`), returning `0.0` (unrelated) to `1.0` (same direction). | `cosine([1, 1, 0], [1, 0, 0])` -> `0.707` |
| **Bag-of-Words & Vocab Set `\|`** | Builds a shared sorted word list across all docs + query using set union `\|`, then represents each text as a float count vector over that vocabulary. | `vocab = sorted(doc_tokens \| set(q_tokens))` |
| **`enumerate(..., start=1)`** | Loops over a list while providing a running counter starting at `1` instead of `0`—ideal for 1-based ranking positions. | `for rank, doc_id in enumerate(docs, start=1):` |
| **`dict.get(key, default)`** | Looks up `key` in a dictionary and returns `default` (such as `0.0`) instead of raising `KeyError` when `key` is not yet present. | `scores[d] = scores.get(d, 0.0) + delta` |
| **RRF `1 / (k + rank)`** | Reciprocal Rank Fusion: converts retriever rank positions into comparable scores (`1 / (60 + rank)`) and sums them across retrievers. | Rank `#1` adds `1 / 61 = 0.01639` |
| **`sorted(..., key=lambda ...)`** | Sorts items using an inline `lambda` function to pick the sort key; `reverse=True` puts largest values first. | `sorted(scores.items(), key=lambda p: p[1], reverse=True)` |

---

## Part 1: Core Python — Every Concept & Syntax Used in Lesson 17

### 1.1 Sliding-Window Chunking with Overlap (`range`, Slicing, `join`, `break`)
Suppose a 50-page policy handbook is broken into searchable pieces. If you slice with **zero overlap** (`[0:100]`, `[100:200]`), a critical rule sitting across words `98–103` gets cut in half. Adding **overlap** keeps boundary context intact across neighboring chunks:
```python
words = ["one", "two", "three", "four", "five", "six", "seven"]
# chunk_size=4, overlap=1 -> step = 4 - 1 = 3
# start=0 -> words[0:4] -> "one two three four"
# start=3 -> words[3:7] -> "four five six seven"
# Now start + chunk_size (3 + 4 = 7) >= len(words) (7) -> break!
```
Look at why every guard in `chunk_text` exists:
1. **`if overlap < 0 or overlap >= chunk_size: raise ValueError(...)`**: If `overlap == chunk_size`, then `step = chunk_size - overlap = 0`, and Python's `range(0, len(words), 0)` crashes with `ValueError: range() arg 3 must not be zero`. Validating upfront gives a clear error message.
2. **`words = text.split()` & `if not words: return []`**: Calling `.split()` with no argument splits on any whitespace and strips leading/trailing blanks—so `""` and `"   "` both produce `[]`, which is falsy (`not words` is `True`).
3. **`if start + chunk_size >= len(words): break`**: Suppose `words` has `6` items (`["a","b","c","d","e","f"]`), `chunk_size=4`, `overlap=1` (`step=3`):
   - `start=0`: `words[0:4]` = `"a b c d"` (`0 + 4 < 6`, keep going)
   - `start=3`: `words[3:7]` = `"d e f"` (`3 + 4 >= 6`, `break`!). Without `break`, Python would keep stepping if `len(words)` were `7` or emit redundant trailing tails like `["d"]` when `chunk_size=4, overlap=3`.

### 1.2 Regex Tokenization (`re.findall` & Raw Strings)
```python
def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9_]+", text.lower())
```
- **`text.lower()`**: Normalizes `"ERR_503"` and `"err_503"` so case differences don't cause misses.
- **`r"[a-z0-9_]+"`**: The `r` makes it a **raw string**; `[a-z0-9_]` matches lowercase letters, digits, and underscores (preserving error codes like `err_503` as one token rather than splitting on `_`); `+` means "1 or more consecutive characters."

### 1.3 Vector Math: `zip()`, Generator Expressions, `math.sqrt()`, & Cosine Similarity
A **bag-of-words vector** turns text into a list of numbers—one slot per word in a shared vocabulary (`vocab = ["api", "error", "refund"]`):
- `"api error"` -> `[1.0, 1.0, 0.0]`
- `"api"` -> `[1.0, 0.0, 0.0]`

**Cosine similarity** measures the cosine of the angle between two vectors (`0.0` = perpendicular / zero shared words, `1.0` = pointing in the exact same direction, regardless of how long the document is):
$$\text{cosine}(a, b) = \frac{\sum_i a_i b_i}{\sqrt{\sum_i a_i^2} \cdot \sqrt{\sum_i b_i^2}}$$

In Python:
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
Let's trace `[1.0, 1.0, 0.0]` vs `[1.0, 0.0, 0.0]`:
- `zip(a, b)` yields `(1.0, 1.0), (1.0, 0.0), (0.0, 0.0)`.
- `dot` = `1.0*1.0 + 1.0*0.0 + 0.0*0.0` = `1.0`.
- `norm_a` = `math.sqrt(1.0 + 1.0 + 0.0)` = `1.4142...`.
- `norm_b` = `math.sqrt(1.0 + 0.0 + 0.0)` = `1.0`.
- `1.0 / (1.4142 * 1.0)` = `0.7071...` (`round(..., 3)` -> `0.707`).
- Notice the **zero-vector guard** (`if norm_a == 0.0 or norm_b == 0.0: return 0.0`): if a query contains no known vocabulary words, both dot product and norm are `0.0`, and dividing `0.0 / 0.0` would crash with `ZeroDivisionError`.

### 1.4 Set Union (`|`), Comprehensions, Closures, and `list.count()`
Look at lines 103–110 of `example_17.py`:
```python
vocab = sorted({tok for text in docs.values() for tok in tokenize(text)} | set(q_tokens))

def to_vec(tokens: list[str]) -> list[float]:
    return [float(tokens.count(term)) for term in vocab]
```
- **Nested set comprehension `{tok for text in docs.values() for tok in tokenize(text)}`**: Loops over every document string in `docs.values()`, tokenizes it, and collects every unique token into a `set`.
- **Set union `|`**: Combines document tokens with `set(q_tokens)` so query words are also part of the shared coordinate system.
- **`sorted(...)`**: Turns that unordered `set` into a deterministic alphabetically sorted `list[str]` so vector positions always align.
- **Closure `to_vec`**: A helper function defined inside `main()` that reads `vocab` from the enclosing scope and calls `tokens.count(term)` (counts how many times `term` appears in `tokens`) converted to `float`.

### 1.5 Reciprocal Rank Fusion (`enumerate`, `dict.get`, `lambda`, `sorted`)
Suppose Keyword Search outputs integer hit counts (`0..3`) and Vector Search outputs cosine scores (`0.0..1.0`). Adding raw scores directly is broken because scale `3` swamps scale `0.6`!
**RRF** ignores raw scores and converts each list's **1-based rank** (`1, 2, 3...`) into a smooth score:
$$\text{RRF}(d) = \sum_{r} \frac{1}{k + \text{rank}_r(d)}$$
```python
def reciprocal_rank_fusion(ranked_lists: list[list[str]], k: int = 60) -> list[tuple[str, float]]:
    scores: dict[str, float] = {}
    for doc_list in ranked_lists:
        for rank, doc_id in enumerate(doc_list, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + (1.0 / (k + rank))
    return sorted(scores.items(), key=lambda pair: pair[1], reverse=True)
```
- **`k: int = 60`**: Default parameter (60 is standard in RAG research so rank `#1` vs `#2` isn't overly spiky).
- **`enumerate(doc_list, start=1)`**: Yields `(1, first_doc), (2, second_doc), ...`.
- **`scores.get(doc_id, 0.0)`**: Safely defaults to `0.0` on a document's first appearance.
- **`key=lambda pair: pair[1]`**: `scores.items()` yields `(doc_id, score)` tuples; `lambda pair: pair[1]` tells `sorted()` to compare by `score` (`pair[1]`), and `reverse=True` puts the highest fused score first.
- *(Tip for deterministic tie-breaking in `exercise_17.py`: sorting with `key=lambda pair: (-pair[1], pair[0])` without `reverse=True` puts highest scores first via `-pair[1]` and breaks exact ties alphabetically by `pair[0]`!)*

---

## Part 2: Agentic AI Concepts Explained Simply

### 2.1 Why Chunking + Overlap Matters Before Embedding
LLMs and embedding models have context limits, and embedding a 20-page document into one single vector blurs all topics together. Splitting documents into focused chunks (`chunk_size`) makes retrieval sharp, while adding `overlap` ensures a fact spanning a chunk boundary appears whole in at least one chunk.

### 2.2 Why Hybrid RAG (Keyword + Vector + RRF) Beats Vector-Only Search
Naive RAG (*chunk -> dense embed -> cosine top-k*) fails surprisingly often on enterprise queries:
- **Dense semantic vectors** shine at meaning and synonyms (*"slow payments"* <-> *"checkout latency"*).
- **Keyword / BM25 search** shines at exact rare identifiers (*`"ERR_503"`, `"INV-9921"`, `"CVE-2025-114"`, function names*) that semantic models tend to smudge into generic "error" concepts.

**Hybrid RAG** runs both retrievers in parallel and fuses their ranked lists with **RRF**. Documents that score well in *both* keyword and vector search accumulate `1/(60+rank)` from both lists and rise cleanly to the top—without fragile manual weight tuning.

### 2.3 Mapping This Lesson to Production Stacks
In this lesson you implemented the complete algorithm in pure Python so there is zero black-box magic:
- Replace `to_vec()` bag-of-words with an embedding API (e.g., `text-embedding-004` or OpenAI `text-embedding-3-small`).
- Replace the keyword dict with SQLite FTS5 / BM25.
- Store vectors in `sqlite-vec`, `pgvector`, or `Qdrant`.
- Keep the **exact same `reciprocal_rank_fusion()` function** to merge BM25 + vector results!

---

## Part 3: Line-by-Line Walkthrough of `example_17.py`

Open [example_17.py](example_17.py) and trace its execution:

1. **Lines 13–14 (Imports):** Imports `math` (for `math.sqrt`) and `re` (for `re.findall`).
2. **Lines 17–34 (`chunk_text`):**
   - Lines 20–21 validate `0 <= overlap < chunk_size` (raising `ValueError` otherwise).
   - Lines 22–24 split on whitespace and return `[]` for blank inputs.
   - Lines 26–33 step through `range(0, len(words), chunk_size - overlap)`, slice `words[start : start + chunk_size]`, join with `" "`, and `break` once `start + chunk_size >= len(words)`.
3. **Lines 37–40 (`tokenize`):** Lowercases text and extracts `[a-z0-9_]+` tokens.
4. **Lines 43–53 (`cosine_similarity`):** Computes dot product via `zip(a, b)`, norms via `math.sqrt`, returns `0.0` if either norm is `0.0`, else `dot / (norm_a * norm_b)`.
5. **Lines 56–69 (`reciprocal_rank_fusion`):** Sums `1.0 / (k + rank)` across all ranked lists using `enumerate(..., start=1)` and `.get(doc_id, 0.0)`, returning `(doc_id, score)` tuples sorted descending.
6. **Lines 77–81 (`Part A — Simple Chunking & Cosine Basics`):**
   - Chunks `"one two three four five six seven"` (`size=4, overlap=1`) into `['one two three four', 'four five six seven']`.
   - Prints `Cosine([1, 1, 0], [1, 0, 0]): 0.707`.
7. **Lines 86–117 (`Part B — Hybrid RAG Retrieval`):**
   - Lines 87–93 define 3 docs (`doc_1`, `doc_2`, `doc_3`) and query `"ERR_503 checkout latency"`.
   - Lines 96–100 compute `kw_scores` (how many unique query tokens appear in each doc) and sort to produce `keyword_ranked = ['doc_1', 'doc_3', 'doc_2']`.
   - Lines 103–111 build the shared sorted `vocab`, vectorize docs and query via `to_vec`, score with `cosine_similarity`, and sort to produce `vector_ranked = ['doc_1', 'doc_3', 'doc_2']`.
   - Lines 114–117 fuse both rankings with `reciprocal_rank_fusion([keyword_ranked, vector_ranked])`, printing `('doc_1', 0.0328)` (`1/61 + 1/61`), `('doc_3', 0.0323)` (`1/62 + 1/62`), and `('doc_2', 0.0317)` (`1/63 + 1/63`).

---

## Part 4: Step-by-Step Guide for `exercise_17.py`

Open [exercise_17.py](exercise_17.py) and implement the two functions:

1. **`chunk_words(text: str, chunk_size: int, overlap: int) -> list[str]`**
   - Validate `if overlap < 0 or overlap >= chunk_size: raise ValueError("...")`.
   - `words = text.split()`; if `not words: return []`.
   - Loop `for start in range(0, len(words), chunk_size - overlap):`, append `" ".join(words[start : start + chunk_size])`, and `if start + chunk_size >= len(words): break`.
2. **`reciprocal_rank_fusion(ranked_lists: list[list[str]], k: int = 60) -> list[str]`**
   - Notice the return type difference from `example_17.py`: here you return **`list[str]`** (just the ordered doc IDs, not `(doc_id, score)` tuples!).
   - Accumulate `scores[doc_id] = scores.get(doc_id, 0.0) + (1.0 / (k + rank))` with `enumerate(doc_list, start=1)`.
   - Sort `scores.items()` by `key=lambda pair: (-pair[1], pair[0])` and return `[doc_id for doc_id, _ in sorted_items]`.
3. **What `run_checks()` verifies:**
   - Empty input `""` -> `[]`; `"a b c d e f"` (`size=4, overlap=1`) -> `["a b c d", "d e f"]`; short input `"one two"` (`size=5, overlap=1`) -> `["one two"]`.
   - Invalid `overlap >= chunk_size` (`3 >= 3`) raises `ValueError`.
   - RRF on `[["d2", "d1", "d3"], ["d1", "d2", "d4"]]` places `{"d1", "d2"}` in the top 2 and `"d3"`/`"d4"` last.

Run both files to verify:
```bash
python module_06_persistence_and_hybrid_rag/lessons/lesson_17_chunking_embeddings_and_hybrid_rag/example_17.py
python module_06_persistence_and_hybrid_rag/lessons/lesson_17_chunking_embeddings_and_hybrid_rag/exercise_17.py
```

---

## Common Pitfalls

1. **Allowing `overlap >= chunk_size`:** Makes `step = chunk_size - overlap <= 0`, which crashes `range()` or creates an infinite loop.
2. **Forgetting the zero-norm check in `cosine_similarity`:** Dividing `0.0 / 0.0` raises `ZeroDivisionError` whenever a query shares zero words with a document.
3. **Adding unnormalized raw BM25 + cosine scores directly:** Integer keyword counts (`0..15`) overpower cosine scores (`0.0..1.0`); always fuse ranks with RRF.
4. **Starting `enumerate()` at `0` instead of `1` in RRF:** Official RRF uses 1-based ranks (`1 / (k + 1)` for first place).
5. **Returning `(doc_id, score)` tuples in `exercise_17.py`:** `example_17.py` returns `list[tuple[str, float]]`, whereas `exercise_17.py` checks `list[str]` (`fused[0] in {"d1", "d2"}`).

### Quick Check Questions
1. Why must `overlap` always be strictly less than `chunk_size`? *(Answer: Otherwise `step = chunk_size - overlap` is `0` or negative, so the sliding window never moves forward.)*
2. Why does Hybrid Search beat vector-only RAG on error codes and invoice IDs? *(Answer: Exact keyword search matches rare tokens like `ERR_503` directly, whereas dense embeddings often blur exact identifiers.)*
3. Why does RRF compute `1 / (k + rank)` instead of summing raw retriever scores? *(Answer: Different retrievers produce incomparable numeric scales, while 1-based rank positions are always on the same scale.)*
4. What does `zip(a, b)` do inside `cosine_similarity(a, b)`? *(Answer: It pairs elements at matching indices `(a[i], b[i])` so we can multiply and sum them into the dot product.)*
5. What happens if `norm_a == 0.0` and we don't guard before dividing `dot / (norm_a * norm_b)`? *(Answer: Python raises `ZeroDivisionError`.)*
