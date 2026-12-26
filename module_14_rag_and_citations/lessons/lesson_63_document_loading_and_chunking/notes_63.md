# Lesson 63: Document Loading & Chunking

**Lesson Goal:** Load enterprise documents into typed `Document` dataclasses, split them into overlapping sliding-window `Chunk` objects by words or characters, and preserve source metadata (`doc_id`, `section`, `chunk_index`) so every retrieved fact stays traceable.  
**Estimated Time:** 30–35 minutes  
**Prerequisites:** Modules 01–13 (lists, slicing, `while` loops, `@dataclass(frozen=True)`, raising `ValueError`, string `.split()` / `.join()`)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **RAG** | Retrieval-Augmented Generation: look up relevant facts first, then answer from them. | Taking an open-book exam instead of answering from memory. | `chunks = chunk_words(doc)` |
| `Document` | Frozen dataclass holding one raw source file plus its identifiers. | A whole policy binder with a title and tab label. | `Document("POL-104", "Refunds", "billing", text)` |
| `Chunk` | Frozen dataclass holding a smaller, retrieval-sized slice of a `Document`. | One photocopied index card stamped with its binder ID. | `Chunk("POL-104#c0", "POL-104", "billing", 0, slice_text)` |
| **Sliding window** | Moving a fixed-size frame forward through text step by step. | Reading a long scroll through a cardboard cutout frame. | `words[start : start + chunk_size]` |
| `chunk_size` | Maximum number of words (or characters) placed into each chunk. | How many lines fit on one index card. | `chunk_size=12` |
| `overlap` | How many words (or characters) repeat from the end of one chunk to the start of the next. | Repeating the last line of page 1 at the top of page 2. | `step = chunk_size - overlap` |
| **Metadata / provenance** | Identifying fields (`doc_id`, `section`, `chunk_index`) copied onto every chunk. | The binder number and page stamp on every photocopy. | `chunk_id=f"{doc.doc_id}#c{chunk_index}"` |
| **Boundary split** | Slicing right through the middle of a sentence or rule when `overlap=0`. | Tearing a recipe in half between "preheat" and "375°F." | `overlap=4` keeps facts intact |

---

## Part 1: Core Python — Step by Step

### 1.1 Modeling Documents & Chunks with Frozen Dataclasses
When you index hundreds of policies, mutating a chunk by accident makes debugging impossible. Using `@dataclass(frozen=True)` gives you clean, immutable records with readable printing for free:

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Document:
    doc_id: str
    title: str
    section: str
    text: str

@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    doc_id: str
    section: str
    chunk_index: int
    text: str
```

Notice `chunk_id` combines `doc_id` and `chunk_index` (for example, `"POL-104#c1"`). That single string uniquely identifies both the source file *and* which slice inside it was retrieved.

### 1.2 Splitting Text into Clean Words
`str.split()` with no arguments splits on *any* run of whitespace (spaces, tabs, newlines) and automatically ignores leading/trailing blanks:

```python
print("hello world test".split())
```

**Exact output:**
```text
['hello', 'world', 'test']
```

### 1.3 Sliding-Window Slicing with Overlap
To move a window of size `chunk_size` forward with `overlap` repeated items, your step size is:

```text
step = chunk_size - overlap
```

If `overlap == 0`, the frame jumps a full `chunk_size` each time (no repeated words). If `chunk_size = 4` and `overlap = 2`, the frame moves forward by `step = 2`:

```python
words = "alpha beta gamma delta epsilon zeta".split()
step = 4 - 2
print([words[i : i + 4] for i in range(0, len(words) - 2, step)])
```

**Exact output:**
```text
[['alpha', 'beta', 'gamma', 'delta'], ['gamma', 'delta', 'epsilon', 'zeta']]
```

Look closely: `'gamma'` and `'delta'` appear in *both* chunks. Any phrase containing `"gamma delta"` is completely preserved instead of being severed across two separate windows.

### 1.4 Why Parameter Guards Matter
What happens if a caller passes `chunk_size=12, overlap=12`? Then `step = 12 - 12 = 0`—an infinite `while` loop that fills memory until your process crashes! Guarding immediately with `ValueError` turns a catastrophic hang into a loud, clear bug report:

```python
if chunk_size <= 0:
    raise ValueError("chunk_size must be positive")
if overlap < 0 or overlap >= chunk_size:
    raise ValueError("overlap must satisfy 0 <= overlap < chunk_size")
```

### 1.5 Stopping Cleanly at the Tail
Inside the `while start < len(words):` loop, add:

```python
if start + chunk_size >= len(words):
    break
```

Without that early `break`, a short document could emit redundant shrinking tail chunks that repeat words you already captured completely in the previous window.

### 1.6 Word Chunking vs. Character Chunking
- **Word chunking** never cuts a word like `"signing"` into `"sig"` and `"ning"`, so it pairs cleanly with keyword search (BM25) and human-readable citations.
- **Character chunking** enforces a hard byte/character budget (useful when a model or API strictly caps input length or text lacks spaces, like minified logs).

---

## Part 2: Agentic AI Connection

Why can't you just dump entire enterprise runbooks into an LLM prompt?

1. **Context noise hurts accuracy:** Sending 40 pages of unrelated policies buries the single sentence that matters.
2. **Cost & latency:** Every extra token costs money and slows down time-to-first-token.
3. **Citation precision:** Users want to know *which* rule (`[POL-104#c1]`) backed the agent's answer, not "somewhere in the handbook."

At the same time, **naive chunking (`overlap=0`) silently breaks retrieval**. Imagine a billing policy:

```text
Chunk 0 (overlap=0): "...approved automatically by support"
Chunk 1 (overlap=0): "agents. Refunds of $500 or more..."
```

Now someone searches for `"support agents. Refunds of $500"`. Neither chunk contains the full phrase! With `overlap=4`, those boundary words appear together inside `POL-104#c1`:

- **Section & ID metadata (`section="billing"`, `doc_id="POL-104"`)** lets your agent filter by department *before* ranking—for instance, restricting an incident bot strictly to `section="incident-response"`.
- **Immutable `chunk_id` values (`POL-104#c1`)** become the exact keys used in Lessons 64–67 for BM25 ranking, vector fusion, and citation verification.

---

## Part 3: Line-by-Line Walkthrough of `example_63.py`

1. **`Document` dataclass (lines 16–22):** Immutable source record storing `doc_id`, `title`, `section`, and raw `text`.
2. **`Chunk` dataclass (lines 26–32):** Immutable slice storing `chunk_id`, `doc_id`, `section`, `chunk_index`, and sliced `text`.
3. **`chunk_words(...)` (lines 36–71):** Validates `chunk_size > 0` and `0 <= overlap < chunk_size`, splits on whitespace, returns `[]` for empty text, computes `step = chunk_size - overlap`, loops with `while start < len(words)`, stamps `f"{doc.doc_id}#c{chunk_index}"`, and breaks as soon as the window reaches the end of `words`.
4. **`chunk_chars(...)` (lines 75–111):** Normalizes whitespace via `" ".join(doc.text.split())` and slices fixed character spans (`max_chars=55, overlap=15`) with `f"{doc.doc_id}#char{chunk_index}"` IDs.
5. **`main()` (lines 115–165):** Loads two realistic documents (`POL-104` and `RB-AUTH`), chunks both with `chunk_size=12, overlap=4`, compares `overlap=0` vs. `overlap=4` on a boundary-spanning phrase, and previews character chunks for `RB-AUTH`.

**Verified output from `example_63.py`:**
```text
Loaded 2 documents -> 8 overlapping word chunks:

  [POL-104#c0] section=billing idx=0
    Standard refunds under $500 are approved automatically by support agents. Refunds of
  [POL-104#c1] section=billing idx=1
    support agents. Refunds of $500 or more require finance director sign-off within
  [POL-104#c2] section=billing idx=2
    finance director sign-off within two business days. Original payment methods are credited
  [POL-104#c3] section=billing idx=3
    payment methods are credited within five business days.
  [RB-AUTH#c0] section=incident-response idx=0
    Error E503-AUTH indicates the token signing service timed out. Check Redis latency
  [RB-AUTH#c1] section=incident-response idx=1
    out. Check Redis latency first, then rotate stale gateway pods. Escalate to
  [RB-AUTH#c2] section=incident-response idx=2
    gateway pods. Escalate to the Identity on-call engineer if errors persist past
  [RB-AUTH#c3] section=incident-response idx=3
    if errors persist past ten minutes.

Boundary preservation check:
  Query phrase: 'support agents. Refunds of $500'
  Hits with overlap=0: []
  Hits with overlap=4: ['POL-104#c1']

Character chunking preview (5 chunks for RB-AUTH):
  [RB-AUTH#char0] len=55 -> 'Error E503-AUTH indicates the token signing service tim'
  [RB-AUTH#char1] len=54 -> 'ing service timed out. Check Redis latency first, then'
```

Look at the character preview too: `'tim'` and `'ing'` are sliced mid-word—showing exactly why word-based chunking is preferred whenever whitespace exists.

---

## Part 4: Common Errors & Fixes

All four outputs below were reproduced verbatim on Python 3.12.16:

### 1. Mutating a field on a frozen `Chunk`
```text
Traceback (most recent call last):
  File "<string>", line 6, in <module>
  File "<string>", line 4, in __setattr__
dataclasses.FrozenInstanceError: cannot assign to field 'chunk_id'
```
**Fix:** Treat chunks as immutable; construct a new `Chunk(...)` (or use `dataclasses.replace(chunk, ...)`) if you need a modified copy.

### 2. Missing metadata key while loading raw dicts
```text
Traceback (most recent call last):
  File "<string>", line 2, in <module>
KeyError: 'section'
```
**Fix:** Validate required keys during ingestion, or supply a clear default with `item.get("section", "general")` only when missing metadata is acceptable.

### 3. Passing `step=0` (same idea as `overlap == chunk_size`)
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
ValueError: range() arg 3 must not be zero
```
**Fix:** Always enforce `0 <= overlap < chunk_size` before computing `step = chunk_size - overlap`.

### 4. Omitting a required field when constructing `Document`
```text
Traceback (most recent call last):
  File "<string>", line 6, in <module>
TypeError: Document.__init__() missing 1 required positional argument: 'title'
```
**Fix:** Pass every field (`doc_id`, `title`, `section`, `text`) using keyword arguments for clarity and fewer ordering mistakes.

---

## Part 5: Quick Check Quiz & Mini Challenge

1. **If `chunk_size=12` and `overlap=4`, how many words forward does the window advance on each iteration?**
   <details><summary>Show Answer</summary><code>12 - 4 = 8</code> words per step.</details>

2. **Why is `overlap >= chunk_size` rejected with `ValueError`?**
   <details><summary>Show Answer</summary>Because <code>step = chunk_size - overlap</code> would be zero or negative, causing an infinite loop or backward stepping.</details>

3. **Why copy `doc_id` and `section` onto every `Chunk` instead of keeping them only on `Document`?**
   <details><summary>Show Answer</summary>Retrievers rank individual chunks, not whole documents. Copying metadata lets downstream steps filter by section and emit exact citations like <code>[POL-104#c1]</code> without extra joins.</details>

4. **What is the main downside of character chunking compared to word chunking?**
   <details><summary>Show Answer</summary>Character slices can split right in the middle of words (like <code>'tim'</code> / <code>'ing'</code>), degrading keyword matching and readability.</details>

5. **Why does `chunk_words` break when `start + chunk_size >= len(words)`?**
   <details><summary>Show Answer</summary>Because the current window already reached the end of the document; looping again would only create shorter duplicate tail chunks.</details>

### Mini Extension Challenge
Add a `chunk_sentences(doc: Document, max_sentences: int = 2, overlap: int = 1) -> list[Chunk]` helper to `example_63.py` that splits on sentence boundaries (`. `, `! `, `? `) so chunks never begin or end mid-sentence.

---

## Run Commands

Run from the repository root (`learn-python-with-agentic-ai-`):

```bash
python3 module_14_rag_and_citations/lessons/lesson_63_document_loading_and_chunking/example_63.py
python3 module_14_rag_and_citations/lessons/lesson_63_document_loading_and_chunking/exercise_63.py
python3 module_14_rag_and_citations/lessons/lesson_63_document_loading_and_chunking/solution_63.py
```
