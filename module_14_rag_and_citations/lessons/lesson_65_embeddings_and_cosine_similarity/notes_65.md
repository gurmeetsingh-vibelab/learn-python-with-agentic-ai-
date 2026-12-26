# Lesson 65: Embeddings & Cosine Similarity

**Lesson Goal:** Understand embeddings as numeric meaning-arrows, build a deterministic pure-Python embedding adapter (concept groups + hashed character 3-grams), implement dot product, magnitude (`math.sqrt`), and cosine similarity with zero-vector safety guards, and match paraphrased user questions to the right policy.  
**Estimated Time:** 35–40 minutes  
**Prerequisites:** Modules 01–13 (`zip(..., strict=True)`, `math.sqrt`, `hashlib`, lists, floats) & Lesson 64

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **Embedding (vector)** | A fixed-length list of floats representing a piece of text's meaning. | GPS coordinates placing topics on a map of ideas. | `vec = embed_text("money back")` |
| **Dimension** | One slot/axis in the vector (e.g., index `0` = `billing_refund`). | One slider on a mixing board. | `vec[0] += 2.0` |
| **Embedding adapter** | Clean wrapper exposing `.embed(text) -> list[float]` so backends are swappable. | A universal wall-plug adapter for electricity. | `embedder.embed(chunk.text)` |
| **Dot product** | Sum of pairwise products across two equal-length vectors. | Measuring how much two flashlights point the same way. | `sum(x * y for x, y in zip(a, b, strict=True))` |
| **Magnitude (L2 norm)** | Straight-line length of a vector: $\sqrt{\sum x_i^2}$. | Length of an arrow drawn from `(0, 0)` to `(x, y)`. | `math.sqrt(sum(x * x for x in vec))` |
| **Cosine similarity** | Angle-based similarity from `-1.0` (opposite) to `1.0` (same direction), ignoring arrow length. | Checking whether two compass needles point the same way. | `dot / (mag_a * mag_b)` |
| **Zero vector** | An all-zero vector `[0.0, 0.0, ...]` with magnitude `0.0` (no direction). | Standing still—there is no compass heading to compare. | `if mag_a == 0.0 or mag_b == 0.0: return 0.0` |
| **Char n-gram** | Short overlapping character window (like 3-grams `"ref"`, `"efu"`, `"fun"`). | Spelling fingerprints resilient to minor suffixes/typos. | `compact[i : i + 3]` |

---

## Part 1: Core Python — Step by Step

### 1.1 Vector Intuition in Plain English
Picture two dimensions: `[refund_topic, security_topic]`.
- `"I want my money back"` becomes `[1.0, 0.0]` (points right).
- `"Refunds require director approval"` becomes `[1.0, 0.0]` (points right!).
- `"My laptop was stolen"` becomes `[0.0, 1.0]` (points up—90° away).

Because **cosine similarity measures the angle** between vectors, `[3.0, 4.0]` and `[6.0, 8.0]` (same direction, double the length) have similarity **`1.0`**, while `[1.0, 0.0]` and `[0.0, 1.0]` (orthogonal / unrelated) have similarity **`0.0`**.

### 1.2 Dot Product & Magnitude
$$\text{dot}(a, b) = \sum_{i} a_i b_i \qquad \|a\| = \sqrt{\sum_i a_i^2} \qquad \cos(a, b) = \frac{\text{dot}(a, b)}{\|a\| \cdot \|b\|}$$

```python
import math

a, b = [3.0, 4.0], [6.0, 8.0]
dot = sum(x * y for x, y in zip(a, b, strict=True))
mag_a = math.sqrt(sum(x * x for x in a))
mag_b = math.sqrt(sum(y * y for y in b))
print(dot, mag_a, mag_b, round(dot / (mag_a * mag_b), 3))
```

**Exact output:**
```text
50.0 5.0 10.0 1.0
```

And for perpendicular vectors `[1.0, 0.0]` and `[0.0, 1.0]`:

```python
print(round(sum(x * y for x, y in zip([1.0, 0.0], [0.0, 1.0])), 3))
```

**Exact output:**
```text
0.0
```

### 1.3 Zero-Vector Safety Guard
Empty text or text with zero known features produces an all-zero vector (`magnitude == 0.0`). Dividing by `0.0` crashes your entire agent pipeline. Always short-circuit:

```python
if mag_a == 0.0 or mag_b == 0.0:
    return 0.0
```

### 1.4 Why `hashlib.blake2b` Instead of Built-in `hash()`?
Python randomizes built-in `hash()` on every process restart (`PYTHONHASHSEED`) for security. If you bucket character 3-grams using `hash(trigram)`, vectors saved yesterday won't match queries run today! `hashlib.blake2b` gives the exact same integer bucket on every machine and every run.

### 1.5 Adapter Pattern: Zero-Dependency Today, Neural Models Tomorrow
Our pure-Python `embed_text()` is intentionally a **deterministic adapter**: it maps curated domain concepts (`billing_refund`, `security_incident`, `auth_login`, etc.) plus hashed char 3-grams into a fixed-length `list[float]`. In production you can swap in OpenAI/Gemini/BGE embeddings inside `embed_text()` without changing a single line of `cosine_similarity()` or `semantic_search()`.

---

## Part 2: Agentic AI Connection

Users almost never speak in policy vocabulary:

| What the user asks | What the policy says | Shared words? |
| :--- | :--- | :--- |
| `"How do I get my money back for a big charge?"` | `"Refunds of $500 or more require finance director approval."` | **Almost none!** |
| `"Someone took my work computer!"` | `"Report a lost or stolen laptop to security..."` | **Zero!** |
| `"Users see slow sign in failures"` | `"Auth service timeout (503) indicates credential verification latency."` | **Zero!** |

Keyword search (BM25) scores **`0.0`** on all three pairs. Semantic embeddings place everyday phrasing (`"money back"`, `"took"`, `"computer"`, `"slow sign in"`) in the **same vector dimensions** as the policy wording (`"refunds"`, `"stolen"`, `"laptop"`, `"timeout"`, `"latency"`), pulling the right chunk to rank #1 automatically.

---

## Part 3: Line-by-Line Walkthrough of `example_65.py`

1. **`CONCEPT_GROUPS` & `NGRAM_BUCKETS` (lines 20–30):** Defines 6 semantic concept axes plus 12 deterministic character-trigram buckets (total vector length = 18).
2. **`_stable_bucket(...)` (lines 39–42):** Uses `hashlib.blake2b(..., digest_size=4)` to map each 3-gram to a repeatable bucket index in `0..num_buckets-1`.
3. **`embed_text(...)` (lines 45–66):** Weights matching concept words heavily (`+2.0`) and adds lighter hashed character 3-gram signals (`+0.25`) so morphology/spelling overlap still nudges scores.
4. **`dot_product(...)` (lines 69–73):** Validates equal vector lengths (`ValueError`) and sums products using `zip(a, b, strict=True)`.
5. **`magnitude(...)` (lines 76–78):** Computes Euclidean length using `math.sqrt`.
6. **`cosine_similarity(...)` (lines 81–89):** Checks matching lengths, guards against zero magnitude (`return 0.0`), and returns `dot_product(a, b) / (mag_a * mag_b)`.
7. **`semantic_search(...)` (lines 92–100):** Embeds the query once, computes cosine similarity against every chunk, sorts descending, and returns `top_k`.
8. **`main()` (lines 104–133):** Runs all three paraphrased queries plus an explicit zero-vector guard check.

**Verified output from `example_65.py`:**
```text
Query: 'How do I get my money back for a big charge?'
  cos=0.457  [POL-104#c0] Refunds of $500 or more require finance director approval.
  cos=0.064  [RB-AUTH#c0] Auth service timeout (503) indicates credential verification latency.

Query: 'Someone took my work computer!'
  cos=0.953  [POL-301#c0] Report a lost or stolen laptop to security so tokens can be revoked.
  cos=0.099  [POL-101#c0] Submit hotel and meal receipts within seven days after travel.

Query: 'Users see slow sign in failures'
  cos=0.920  [RB-AUTH#c0] Auth service timeout (503) indicates credential verification latency.
  cos=0.115  [POL-101#c0] Submit hotel and meal receipts within seven days after travel.

Zero-vector guard check: cosine_similarity([0,0,0], [1,2,3]) = 0.0
```

Notice the massive margin between the right policy (`0.457`, `0.953`, `0.920`) and the runner-up (`0.064`, `0.099`, `0.115`)—even with zero shared exact keywords!

---

## Part 4: Common Errors & Fixes

All four outputs below were reproduced verbatim on Python 3.12.16:

### 1. Missing zero-vector check in `cosine_similarity`
```text
Traceback (most recent call last):
  File "<string>", line 2, in <module>
ZeroDivisionError: float division by zero
```
**Fix:** Always check `if mag_a == 0.0 or mag_b == 0.0: return 0.0` before dividing.

### 2. Comparing vectors of different dimensions with `strict=True`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
ValueError: zip() argument 2 is shorter than argument 1
```
**Fix:** Never mix embeddings produced by different models or configurations (e.g., 18-dim local vectors vs. 1536-dim API vectors); re-index with one consistent embedder.

### 3. Passing a negative number to `math.sqrt`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
ValueError: math domain error
```
**Fix:** Magnitude uses *squares* (`x * x`), which are always non-negative—double-check you didn't write `sum(x)` by mistake.

### 4. Multiplying Python lists directly instead of element-wise
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
TypeError: can't multiply sequence by non-int of type 'list'
```
**Fix:** Plain Python lists don't support element-wise `*` like NumPy arrays; use `sum(x * y for x, y in zip(a, b, strict=True))`.

---

## Part 5: Quick Check Quiz & Mini Challenge

1. **Why do `[3.0, 4.0]` and `[6.0, 8.0]` have cosine similarity `1.0`?**
   <details><summary>Show Answer</summary>Cosine similarity divides by both vector magnitudes, so it measures only direction (angle = 0°), not length.</details>

2. **What should `cosine_similarity([0.0, 0.0], [1.0, 2.0])` return, and why?**
   <details><summary>Show Answer</summary><code>0.0</code>, because a zero vector has magnitude <code>0.0</code> and no direction; guarding prevents a <code>ZeroDivisionError</code>.</details>

3. **Why use `hashlib.blake2b` instead of Python's built-in `hash()` for n-gram bucketing?**
   <details><summary>Show Answer</summary>Built-in <code>hash()</code> is randomized per Python process, so vectors wouldn't be reproducible across runs. <code>blake2b</code> is deterministic everywhere.</details>

4. **Why is `zip(a, b, strict=True)` safer than plain `zip(a, b)`?**
   <details><summary>Show Answer</summary>Plain <code>zip()</code> silently truncates to the shorter list, hiding mismatched embedding dimensions instead of raising <code>ValueError</code>.</details>

5. **What is the biggest weakness of our toy concept-group embedder compared to a neural embedding model?**
   <details><summary>Show Answer</summary>It only recognizes synonyms explicitly listed in <code>CONCEPT_GROUPS</code> (plus char 3-gram overlap); a neural model generalizes across millions of phrases without hand-curated lists.</details>

### Mini Extension Challenge
Add a `"database_ops"` concept group (e.g., `("database", "replica", "lag", "failover", "backup")`) to `example_65.py`, add an `RB-DB` chunk, and verify that `"My read copy is falling behind"` retrieves `RB-DB` at rank #1.

---

## Run Commands

Run from the repository root (`learn-python-with-agentic-ai-`):

```bash
python3 module_14_rag_and_citations/lessons/lesson_65_embeddings_and_cosine_similarity/example_65.py
python3 module_14_rag_and_citations/lessons/lesson_65_embeddings_and_cosine_similarity/exercise_65.py
python3 module_14_rag_and_citations/lessons/lesson_65_embeddings_and_cosine_similarity/solution_65.py
```
