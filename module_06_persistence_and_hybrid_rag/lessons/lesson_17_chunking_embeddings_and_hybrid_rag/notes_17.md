# Lesson 17: Document Chunking, Cosine Similarity & Hybrid RAG

---

## Glossary: Key Terms Used in This Lesson (With Explanations & Examples)

| Term | Plain-English Explanation | Concrete Example |
| :--- | :--- | :--- |
| **Chunking with Overlap** | Splitting long text into fixed-size word windows where adjacent chunks repeat `overlap` boundary words so sentences aren't sliced in half. | `chunk_text("one two three four five", 4, 1)` -> `["one two three four", "four five"]` |
| **`str.split()` & `" ".join()`** | `.split()` breaks text on whitespace into a `list[str]` of words; `" ".join(words)` glues a list of words back into one string with spaces. | `" ".join("a b c".split()[:2])` -> `"a b"` |
| **List Slicing `[start : end]`** | Extracts elements from index `start` up to (not including) `end`, safely capping at the end of the list without crashing. | `words[3 : 7]` -> `["four", "five", "six", "seven"]` |
| **`range(start, stop, step)`** | Generates integer indices starting at `start`, stepping by `step`, stopping before `stop`. | `list(range(0, 7, 3))` -> `[0, 3, 6]` |
| **`ValueError` Validation Guard** | Raising `ValueError` immediately when inputs break an invariant (like `overlap >= chunk_size`) instead of looping forever. | `if overlap < 0 or overlap >= chunk_size: raise ValueError(...)` |
| **`re.findall()` & `[a-z0-9_]+`** | Finds every non-overlapping substring matching a regex pattern and returns them as a `list[str]`. `[a-z0-9_]+` keeps error codes like `err_503` intact. | `re.findall(r"[a-z0-9_]+", "ERR_503 timeout")` -> `["err_503", "timeout"]` |
| **`zip(a, b)`** | Pairs corresponding elements from two lists `(a[0], b[0]), (a[1], b[1]), ...` so you can process matching positions together. | `list(zip([1, 2], [3, 4]))` -> `[(1, 3), (2, 4)]` |
| **Generator Expression** | A memory-light `(expr for item in seq)` loop inside `sum(...)` that computes values one by one without building a temporary list. | `sum(x * y for x, y in zip(a, b))` |
| **Dot Product** | Sum of element-by-element products across two equal-length vectors (`a[0]*b[0] + a[1]*b[1] + ...`). Larger when both vectors share high values in the same dimensions. | `[1, 1, 0] · [1, 0, 0] = 1*1 + 1*0 + 0*0 = 1` |
| **`math.sqrt()`** | Computes the square root of a number; used here to calculate a vector's Euclidean length (L2 norm): $\sqrt{\sum x_i^2}$. | `math.sqrt(1*1 + 1*1)` -> `1.4142...` |
| **Cosine Similarity** | Measures the angle between two vectors regardless of document length (`dot / (norm_a * norm_b)`), returning `0.0` (unrelated) to `1.0` (same direction). | `cosine([1, 1, 0], [1, 0, 0])` -> `0.707` |
| **Bag-of-Words & Vocab Set `\|`** | Builds a shared sorted word list across all docs + query using set union `\|`, then represents each text as a `float` count vector (`list.count()`) over that vocabulary. | `vocab = sorted(doc_tokens \| set(q_tokens))` |
| **`enumerate(..., start=1)`** | Loops over a list while providing a running counter starting at `1` instead of `0`—ideal for 1-based ranking positions. | `for rank, doc_id in enumerate(docs, start=1):` |
| **`dict.get(key, default)`** | Looks up `key` in a dictionary and returns `default` (such as `0.0`) instead of raising `KeyError` when `key` is not yet present. | `scores[d] = scores.get(d, 0.0) + delta` |
| **RRF `1 / (k + rank)`** | Reciprocal Rank Fusion: converts retriever rank positions into comparable scores (`1 / (60 + rank)`) and sums them across retrievers. | Rank `#1` adds `1 / 61 = 0.01639` |
| **`sorted(..., key=lambda ...)`** | Sorts items using an inline `lambda` function to pick the sort key; `reverse=True` puts largest values first. | `sorted(scores.items(), key=lambda p: p[1], reverse=True)` |
| **`round(x, ndigits)`** | Rounds a floating-point number to `ndigits` decimal places for clean console display. | `round(0.707106, 3)` -> `0.707` |

---

## Part 1: Core Python — Every Concept & Syntax Used in Lesson 17

### 1.1 Sliding-Window Chunking with Overlap (`range`, Slicing, `" ".join`, `break`)
Suppose a 50-page policy handbook is broken into searchable pieces. If you slice with **zero overlap** (`[0:100]`, `[100:200]`), a critical rule sitting across words `98–103` gets cut in half. Adding **overlap** repeats boundary words between neighboring chunks so no fact is orphaned:

```python
words = ["one", "two", "three", "four", "five", "six", "seven"]
# chunk_size=4, overlap=1 -> step = 4 - 1 = 3
# start=0 -> words[0:4] -> "one two three four"
# start=3 -> words[3:7] -> "four five six seven"
# Now start + chunk_size (3 + 4 = 7) >= len(words) (7) -> break!
```

Let's unpack every Python piece in `chunk_text`:
1. **`if overlap < 0 or overlap >= chunk_size: raise ValueError(...)`**: A validation guard. If `overlap == chunk_size`, then `step = chunk_size - overlap = 0`, and Python's `range(0, len(words), 0)` crashes with `ValueError: range() arg 3 must not be zero`. Raising a clear `ValueError` upfront catches bad configuration immediately.
2. **`words = text.split()` & `if not words: return []`**: Calling `.split()` with no argument splits on any whitespace (spaces, tabs, newlines) and strips leading/trailing blanks. Both `""` and `"   "` produce `[]`, which is falsy (`not words` is `True`), so we return `[]` early.
3. **`range(0, len(words), step)` & `words[start : start + chunk_size]`**: Python list slicing automatically caps at `len(words)` without raising `IndexError`—so `words[3:7]` on a 6-word list safely returns `words[3:6]`.
4. **`" ".join(piece)`**: Glues the list of word strings back into a single space-separated string.
5. **`if start + chunk_size >= len(words): break`**: Stops the loop as soon as the current window reaches the end of `words`, preventing redundant tiny trailing chunks (e.g., `["d"]` when `chunk_size=4, overlap=3`).

### 1.2 Regex Tokenization (`re.findall` & Raw Strings `r"..."`)
```python
def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9_]+", text.lower())
```
- **`text.lower()`**: Normalizes `"ERR_503"` and `"err_503"` so uppercase/lowercase differences never cause search misses.
- **`r"[a-z0-9_]+"`**: The `r` prefix makes it a **raw string**. `[a-z0-9_]` is a character class matching lowercase letters, digits, and underscores (keeping identifiers like `err_503` as one token instead of splitting on `_`). The `+` quantifier means *"1 or more consecutive matching characters."*
- **`re.findall(...)`**: Returns a `list[str]` of every matching token in order.

### 1.3 Vector Math: `zip()`, Generator Expressions, `math.sqrt()`, & Cosine Similarity
A **bag-of-words vector** turns text into a list of numbers—one slot per word in a shared vocabulary (`vocab = ["api", "error", "refund"]`):
- `"api error"` $\rightarrow$ `[1.0, 1.0, 0.0]`
- `"api"` $\rightarrow$ `[1.0, 0.0, 0.0]`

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
- **`zip(a, b)`**: Pairs corresponding elements `(1.0, 1.0), (1.0, 0.0), (0.0, 0.0)`.
- **Generator expression `(x * y for x, y in zip(a, b))`**: Computes products one by one inside `sum(...)` without allocating an intermediate list. Here `dot = 1.0*1.0 + 1.0*0.0 + 0.0*0.0 = 1.0`.
- **`math.sqrt(...)`**: Computes the Euclidean length (L2 norm) of each vector: `norm_a = math.sqrt(2.0) = 1.4142...`, `norm_b = math.sqrt(1.0) = 1.0`.
- **`1.0 / (1.4142 * 1.0)`**: Returns `0.7071...` (`round(..., 3)` $\rightarrow$ `0.707`).
- **Zero-vector guard (`if norm_a == 0.0 or norm_b == 0.0: return 0.0`)**: If a query contains no known vocabulary words, its norm is `0.0`, and dividing `0.0 / 0.0` would crash with `ZeroDivisionError`.

### 1.4 Set Union (`|`), Set Comprehensions, Closures, & `list.count()`
```python
vocab = sorted({tok for text in docs.values() for tok in tokenize(text)} | set(q_tokens))

def to_vec(tokens: list[str]) -> list[float]:
    return [float(tokens.count(term)) for term in vocab]
```
- **Nested set comprehension `{tok for text in docs.values() for tok in tokenize(text)}`**: Iterates over every document string in `docs.values()`, tokenizes it, and collects every unique token into a `set`.
- **Set union `|`**: Combines document tokens with `set(q_tokens)` so query words are also represented in the shared coordinate system.
- **`sorted(...)`**: Converts the unordered `set` into a deterministic alphabetically sorted `list[str]` so vector indices always align.
- **Closure `to_vec`**: A helper function defined inside `main()` that reads `vocab` from the enclosing scope and uses `tokens.count(term)` (counts how many times `term` appears in `tokens`) converted to `float`.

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

- **`k: int = 60`**: Default parameter (`60` is the standard smoothing constant in RAG research so rank `#1` vs `#2` isn't overly spiky).
- **`enumerate(doc_list, start=1)`**: Yields `(1, first_doc), (2, second_doc), ...`—1-based ranks!
- **`scores.get(doc_id, 0.0)`**: Looks up `doc_id` and defaults to `0.0` on its first appearance instead of raising `KeyError`.
- **`key=lambda pair: pair[1]`**: `scores.items()` yields `(doc_id, score)` tuples; the inline `lambda` tells `sorted()` to compare by `score` (`pair[1]`), and `reverse=True` puts the highest fused score first.
- *(Tip for deterministic tie-breaking in `exercise_17.py`: sorting with `key=lambda pair: (-pair[1], pair[0])` without `reverse=True` puts highest scores first via `-pair[1]` and breaks exact ties alphabetically by `pair[0]`!)*

---

## Part 2: Agentic AI Concepts Explained Simply

### 2.1 Why Chunking + Overlap & Hybrid RAG Matter
Naive RAG (*chunk $\rightarrow$ dense embed $\rightarrow$ cosine top-k*) fails surprisingly often on enterprise queries:
- **Zero-overlap chunking** slices key rules across chunk boundaries so neither chunk has the full answer.
- **Dense semantic vectors** shine at meaning and synonyms (*"slow payments"* $\leftrightarrow$ *"checkout latency"*), **but** often smudge rare exact identifiers (*`"ERR_503"`, `"INV-9921"`, `"CVE-2025-114"`*).
- **Keyword / BM25 search** shines at exact identifiers, **but** misses paraphrased concepts.

**Hybrid RAG** runs both retrievers in parallel and fuses their ranked lists with **RRF**, promoting chunks that score well across *both* signals—without fragile manual weight tuning.

### 2.2 Example 1: Why Overlapping Chunks Rescue Boundary Facts
Watch how `overlap=0` splits `"100 dollars require zero approval"` in half, while `overlap=2` preserves the complete rule inside chunk 2 and chunk 3:

```python
def chunk_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    words = text.split()
    chunks = []
    for start in range(0, len(words), chunk_size - overlap):
        chunks.append(" ".join(words[start : start + chunk_size]))
        if start + chunk_size >= len(words):
            break
    return chunks

policy = "Standard refunds under 100 dollars require zero approval within 14 days"
print("No overlap (size=5, overlap=0):", chunk_text(policy, 5, 0))
print("With overlap (size=5, overlap=2):", chunk_text(policy, 5, 2))
```

Output:
```text
No overlap (size=5, overlap=0): ['Standard refunds under 100 dollars', 'require zero approval within 14', 'days']
With overlap (size=5, overlap=2): ['Standard refunds under 100 dollars', '100 dollars require zero approval', 'zero approval within 14 days']
```

### 2.3 Example 2: Hybrid Rank Fusion (Keyword + Vector) in Action
Suppose a user searches `"ERR_503 outage mitigation"`. Keyword search ranks `runbook_err503` `#1`, while semantic/vector search ranks `arch_overview` `#1` and `runbook_err503` `#2`. RRF combines both rankings cleanly:

```python
def reciprocal_rank_fusion(ranked_lists: list[list[str]], k: int = 60) -> list[tuple[str, float]]:
    scores: dict[str, float] = {}
    for doc_list in ranked_lists:
        for rank, doc_id in enumerate(doc_list, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + (1.0 / (k + rank))
    return sorted(scores.items(), key=lambda pair: pair[1], reverse=True)

keyword_ranked = ["runbook_err503", "billing_faq", "arch_overview"]
vector_ranked  = ["arch_overview", "runbook_err503", "billing_faq"]

fused = reciprocal_rank_fusion([keyword_ranked, vector_ranked], k=60)
for doc_id, score in fused:
    print(f"{doc_id}: {score:.4f}")
```

Output:
```text
runbook_err503: 0.0325
arch_overview: 0.0323
billing_faq: 0.0320
```

In production stacks, you keep this **exact same `reciprocal_rank_fusion()` function** while upgrading `to_vec()` to an embedding API (e.g., `text-embedding-004`) and keyword search to SQLite FTS5 / BM25.

---

## Practice: Run the Example & Exercise

1. **Run the complete worked example** (chunking, cosine math, and hybrid keyword + vector + RRF retrieval):
   ```bash
   python module_06_persistence_and_hybrid_rag/lessons/lesson_17_chunking_embeddings_and_hybrid_rag/example_17.py
   ```
   Observe how Part A prints the overlapping chunks and cosine `0.707`, and Part B fuses keyword and vector rankings with RRF.

2. **Complete the exercise** in [exercise_17.py](exercise_17.py):
   - Implement `chunk_words(text, chunk_size, overlap)` with `ValueError` validation and early `break` at the end of `words`.
   - Implement `reciprocal_rank_fusion(ranked_lists, k=60)` returning a sorted `list[str]` of document IDs (highest RRF score first, alphabetical ID on ties).
   - Verify your solution with the built-in `assert` checks:
     ```bash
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
