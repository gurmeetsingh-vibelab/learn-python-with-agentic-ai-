# Lesson 64: Keyword Search (TF-IDF & BM25)

**Lesson Goal:** Build a pure-Python BM25 lexical search index using regex tokenization, stop-word filtering, `collections.Counter`, and `math.log`, so your agent retrieves exact error codes (`E503-AUTH`), policy IDs (`POL-104`), and service names reliably.  
**Estimated Time:** 35–40 minutes  
**Prerequisites:** Modules 01–13 (`Counter`, sets, dicts, comprehensions, `math.log`, basic `re.compile`) & Lesson 63

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **Tokenization** | Breaking raw text into searchable lowercase terms (tokens). | Cutting a sentence into individual Scrabble tiles. | `TOKEN_RE.findall(text.lower())` |
| **Stop words** | Ultra-common filler words (`the`, `is`, `of`, `in`) that carry little search signal. | Packing peanuts you toss out to find the item inside. | `[t for t in toks if t not in STOP_WORDS]` |
| **TF (Term Frequency)** | How many times a term appears inside *one* document/chunk. | Counting how often "timeout" shows up on page 3. | `Counter(tokens)["timeout"]` |
| **DF (Document Frequency)** | How many *distinct* documents contain a term at least once. | Counting how many binders mention "service" at all. | `for term in set(tokens): df[term] += 1` |
| **IDF (Inverse Document Frequency)** | Weight that boosts rare terms and shrinks common terms using `math.log`. | A rare stamp (`E503-AUTH`) beats a penny (`service`). | `math.log(1 + (N - df + 0.5) / (df + 0.5))` |
| **BM25** | Modern probabilistic keyword ranking improving TF-IDF with saturation (`k1`) and length normalization (`b`). | A smart librarian who favors exact matches without rewarding word-stuffing. | `idf * (tf * (k1 + 1)) / denom` |
| `k1` (default `1.5`) | Controls TF saturation so repeating a word 20× doesn't score 20× higher. | Diminishing returns on eating slices of pizza. | `tf + k1 * (...)` |
| `b` (default `0.75`) | Controls document-length normalization relative to `avg_dl`. | Adjusting scores for short sticky notes vs. long manuals. | `1 - b + b * (dl / avg_dl)` |

---

## Part 1: Core Python — Step by Step

### 1.1 Tokenization That Keeps Hyphenated IDs Intact
A naive `.split()` leaves punctuation glued to words (`"POL-104:"` != `"pol-104"`). Conversely, a naive regex like `r"[a-z0-9]+"` *shatters* `"E503-AUTH"` into `["e503", "auth"]`. This pattern preserves hyphenated identifiers cleanly:

```python
import re

toks = re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", "Error E503-AUTH in POL-104!".lower())
print(toks)
```

**Exact output:**
```text
['error', 'e503-auth', 'in', 'pol-104']
```

### 1.2 Counting Term Frequency with `collections.Counter`
`Counter` turns any token list into a frequency dictionary in one line:

```python
from collections import Counter

print(Counter(["retry", "timeout", "retry", "auth"]))
```

**Exact output:**
```text
Counter({'retry': 2, 'timeout': 1, 'auth': 1})
```

### 1.3 Why IDF Matters (`math.log`)
Suppose you have `N = 4` chunks: `"e503-auth"` appears in `1` chunk (`df = 1`), while `"service"` appears in `3` chunks (`df = 3`). The smoothed BM25 IDF formula is:

$$\text{IDF}(t) = \ln\!\left(1 + \frac{N - \text{df}(t) + 0.5}{\text{df}(t) + 0.5}\right)$$

Notice the `1 +` inside `math.log(...)`: it guarantees IDF stays strictly positive even when a term appears in *every* document!

```python
import math

print(round(math.log(1 + (4 - 1 + 0.5) / (1 + 0.5)), 3), round(math.log(1 + (4 - 3 + 0.5) / (3 + 0.5)), 3))
```

**Exact output:**
```text
1.204 0.357
```

`"e503-auth"` weighs more than **3.3× higher** than `"service"`!

### 1.4 Counting DF with `set(tokens)`
A subtle bug beginners make is incrementing `df[term]` inside `for term in tokens:`. If `"error"` appears 5 times inside one chunk, `df["error"]` would wrongly jump by 5 instead of 1 (and could exceed `N`!). Always deduplicate per document first with `for term in set(tokens):`.

### 1.5 Putting It Together: Simplified BM25
For each query term appearing `tf` times in a chunk of length `dl` (average length `avg_dl`):

$$\text{score}(q, d) = \sum_{t \in q} \text{IDF}(t) \cdot \frac{\text{tf} \cdot (k_1 + 1)}{\text{tf} + k_1 \cdot \left(1 - b + b \cdot \frac{\text{dl}}{\text{avg\_dl}}\right)}$$

- Repeating `"timeout"` 2× helps more than 1×, **but** repeating it 20× hits a ceiling (controlled by `k1`).
- A concise chunk matching `"E503-AUTH"` outranks a bloated page that mentions it once in passing (controlled by `b`).

---

## Part 2: Agentic AI Connection

Dense vector embeddings (next lesson) are amazing at meaning, **but notoriously fuzzy on exact identifiers**:
- `E503-AUTH` vs. `E504-BILL` look almost identical in character structure, yet they trigger completely different incident runbooks.
- `POL-104` vs. `POL-202` are both "policy codes," yet citing the wrong number gives the user the wrong approval limit.

BM25 solves this cleanly:
- **Zero hallucinations on IDs:** `E503-AUTH` matches `RB-AUTH#c0` directly and returns *nothing* for unrelated chunks (`score > 0.0` filter).
- **Exact service names:** `auth-gateway` stays a single high-IDF token instead of splitting into noisy pieces.
- **Fast & deterministic:** Pure-Python BM25 indexes thousands of policy chunks in milliseconds with zero GPU or network call.

---

## Part 3: Line-by-Line Walkthrough of `example_64.py`

1. **`STOP_WORDS` & `TOKEN_RE` (lines 17–24):** Defines a fast `frozenset` of English filler words and compiles the hyphen-preserving regex once at import time.
2. **`Chunk` dataclass (lines 28–31):** Lightweight chunk record (`chunk_id`, `doc_id`, `text`).
3. **`tokenize(...)` (lines 34–39):** Lowercases text, extracts tokens with `TOKEN_RE.findall(...)`, and strips stop words unless `drop_stop_words=False`.
4. **`compute_idf(...)` (lines 42–55):** Guards empty corpora, counts document frequencies using `set(tokens)` per document, and returns smoothed BM25 IDF weights via `math.log`.
5. **`BM25Index` (lines 59–101):** Precomputes tokenized chunks, `Counter` term frequencies, document lengths, `avg_dl`, and `idf` in `__init__`. `score()` guards `avg_dl == 0.0` and sums BM25 contributions across query terms. `search()` drops zero-score chunks, sorts descending, and returns `top_k`.
6. **`main()` (lines 105–140):** Indexes 4 enterprise runbook/policy chunks, prints the tokenized output and IDF contrast (`e503-auth` vs. `service`), and runs three realistic queries.

**Verified output from `example_64.py`:**
```text
Tokenized RB-AUTH#c0: ['error', 'e503-auth', 'means', 'auth-gateway', 'signing', 'service', 'timed', 'out']
IDF('e503-auth')=1.204 vs IDF('service')=0.357

Query: 'E503-AUTH timeout'
  1.237  [RB-AUTH#c0] Error E503-AUTH means the auth-gateway signing service timed out.

Query: 'POL-104 approval'
  2.346  [POL-104#c0] Policy POL-104: Refunds of $500 or more require finance director approval.

Query: 'service error'
  1.078  [RB-AUTH#c0] Error E503-AUTH means the auth-gateway signing service timed out.
  1.078  [RB-BILL#c0] Billing service timeouts emit error E504-BILL; retry with backoff.
```

Notice one subtle limitation on the very first query: the user wrote `'timeout'` (noun) while the chunk wrote `'timed out'` (verb). BM25 matched `'e503-auth'`, **not** `'timeout'`! That exact vocabulary-mismatch gap is why Lesson 65 adds semantic similarity.

---

## Part 4: Common Errors & Fixes

All four outputs below were reproduced verbatim on Python 3.12.16:

### 1. Taking `math.log(0)` when smoothing is forgotten
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
ValueError: math domain error
```
**Fix:** Use smoothed IDF (`math.log(1.0 + (N - df + 0.5) / (df + 0.5))`) so the argument is always strictly greater than `0`.

### 2. Dividing by `len(doc_lengths)` on an empty corpus
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
ZeroDivisionError: division by zero
```
**Fix:** Guard empty input: `avg_dl = sum(doc_lengths) / len(doc_lengths) if doc_lengths else 0.0`, and return `0.0` from `score()` when `avg_dl == 0.0`.

### 3. Indexing `self.idf[term]` for an out-of-vocabulary query word
```text
Traceback (most recent call last):
  File "<string>", line 2, in <module>
KeyError: 'unknown-code'
```
**Fix:** Use `self.idf.get(term, 0.0)` and skip terms with `tf == 0`.

### 4. Passing nested lists directly to `Counter(...)`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/collections/__init__.py", line 607, in __init__
    self.update(iterable, **kwds)
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/collections/__init__.py", line 699, in update
    _count_elements(self, iterable)
TypeError: unhashable type: 'list'
```
**Fix:** Build one `Counter(tokens)` per document (`[Counter(toks) for toks in tokenized_docs]`), or count hashable strings.

---

## Part 5: Quick Check Quiz & Mini Challenge

1. **Why does `TOKEN_RE = r"[a-z0-9]+(?:-[a-z0-9]+)*"` beat `r"[a-z0-9]+"` for runbooks?**
   <details><summary>Show Answer</summary>It preserves hyphenated codes like <code>e503-auth</code>, <code>pol-104</code>, and <code>auth-gateway</code> as single precise tokens instead of splitting them apart.</details>

2. **What goes wrong if you omit `set(tokens)` when counting document frequency (`df`)?**
   <details><summary>Show Answer</summary>Repeated words inside a single document inflate <code>df</code> past the real number of documents containing the term, distorting (or breaking) IDF weights.</details>

3. **Why did `IDF('e503-auth')` equal `1.204` while `IDF('service')` equaled `0.357`?**
   <details><summary>Show Answer</summary><code>e503-auth</code> appeared in only 1 of 4 chunks (rare = informative), while <code>service</code> appeared in 3 of 4 chunks (common = less distinguishing).</details>

4. **What does the BM25 parameter `k1` prevent?**
   <details><summary>Show Answer</summary>Linear score explosion from keyword stuffing—repeating the same word 20 times yields diminishing score gains instead of 20× the score.</details>

5. **Why does BM25 still miss `'timeout'` when a chunk says `'timed out'`?**
   <details><summary>Show Answer</summary>BM25 matches exact normalized token strings; without stemming or semantic embeddings, different word forms do not overlap.</details>

### Mini Extension Challenge
Add a `min_score: float = 0.5` filter and simple plural/suffix stripping (e.g., `"timeouts"` -> `"timeout"`, `"refunds"` -> `"refund"`) to `tokenize()` in `example_64.py`, and check whether `'E503-AUTH timeout'` gains recall without hurting precision.

---

## Run Commands

Run from the repository root (`learn-python-with-agentic-ai-`):

```bash
python3 module_14_rag_and_citations/lessons/lesson_64_keyword_search_tfidf_bm25/example_64.py
python3 module_14_rag_and_citations/lessons/lesson_64_keyword_search_tfidf_bm25/exercise_64.py
python3 module_14_rag_and_citations/lessons/lesson_64_keyword_search_tfidf_bm25/solution_64.py
```
