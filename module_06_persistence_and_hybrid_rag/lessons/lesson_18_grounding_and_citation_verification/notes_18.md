# Lesson 18: Regex, Sets & Citation Grounding Verification

---

## Glossary: Key Terms Used in This Lesson (With Explanations & Examples)

| Term | Plain-English Explanation | Concrete Example |
| :--- | :--- | :--- |
| **`re.compile(...)`** | Pre-compiles a regular expression pattern once into a reusable regex object so repeated `.findall()` calls stay clean and fast. | `CITATION_RE = re.compile(r"\[([a-zA-Z0-9_]+)\]")` |
| **Raw String `r"..."`** | Prefixing a string with `r` tells Python to treat backslashes literally instead of as escape codes like `\n` or `\t`. | `r"\["` has 2 chars (`\` and `[`); `"\\["` needs double `\` |
| **Escaped `\[` & `\]`** | Inside regex, unescaped `[...]` defines a character class, so `\[` and `\]` are required to match literal square brackets. | `r"\[doc_1\]"` matches literal `[doc_1]` |
| **Capture Group `(...)`** | Parentheses inside a regex tell `.findall()` to extract and return **only** the inner matched portion instead of the surrounding brackets. | `re.findall(r"\[([a-z0-9_]+)\]", "[doc_1]")` -> `["doc_1"]` |
| **`[a-zA-Z0-9_]+`** | Character class matching one or more (`+`) uppercase/lowercase letters, digits, or underscores. | Matches `"doc_1"`, `"RFC_42"`, `"Policy2"` |
| **`{4,}` Quantifier** | Regex quantifier meaning "4 or more repetitions"—used to keep meaningful content words while ignoring tiny stop words (`"are"`, `"of"`, `"in"`). | `re.findall(r"[a-z0-9_]{4,}", "refunds in 14 days")` -> `["refunds", "days"]` |
| **Set Difference (`-`)** | `A - B` returns elements present in set `A` that are **not** in set `B`—ideal for spotting fabricated citation IDs. | `{"doc_1", "doc_99"} - {"doc_1", "doc_2"}` -> `{"doc_99"}` |
| **Set Subset (`<=`)** | `A <= B` checks whether every element in `A` also exists in `B` (equivalent to `not (A - B)`). | `{"doc_1"} <= {"doc_1", "doc_2"}` -> `True` |
| **Set Intersection (`&`)** | `A & B` returns only elements present in **both** set `A` and set `B`—used to measure shared grounding vocabulary. | `{"refunds", "days"} & {"refunds", "auto"}` -> `{"refunds"}` |
| **Order-Preserving Deduplication** | Removing duplicates by tracking seen items in a `set` while appending unseen items to a `list` (unlike `list(set(x))`, which scrambles order). | `if cid not in seen: seen.add(cid); ordered.append(cid)` |
| **Lexical Grounding** | Checking that a draft answer shares real content words with the actual chunks it cites, catching valid-looking tags attached to unrelated claims. | `len(answer_words & cited_words) >= 2` |
| **`dict.keys()` & `sorted()`** | `.keys()` exposes all chunk IDs in `retrieved_chunks`; `sorted(...)` turns an unordered `set` into a deterministic alphabetically sorted `list`. | `sorted(set(cited) - set(retrieved_chunks.keys()))` |
| **`tuple[bool, str]` & `set[str]`** | Type hints: `tuple[bool, str]` means a 2-item `(ok, message)` verdict pair; `set[str]` means an unordered collection of unique strings. | `def verify_citations(...) -> tuple[bool, str]:` |
| **`UPPER_SNAKE_CASE` Constant** | Python naming convention for module-level constants whose value should never be reassigned at runtime. | `CITATION_RE = re.compile(...)` |

---

## Part 1: Core Python — Every Concept & Syntax Used in Lesson 18

### 1.1 Dissecting the Citation Regex (`re.compile`, `r"..."`, `\[`, `(...)`)
Regular expressions (**regex**) let you extract structured tags from free-form LLM text. Let's read every character of `CITATION_RE` left to right:
```python
import re

CITATION_RE = re.compile(r"\[([a-zA-Z0-9_]+)\]")
text = "Enable retries [doc_1] and verify limits [doc_99]."
print(CITATION_RE.findall(text))  # ['doc_1', 'doc_99']
```
1. **`r"..."` (Raw string):** In ordinary strings, Python treats `\n` as a newline and `\t` as a tab. Putting `r` before the quotes disables Python's string escaping so backslashes reach the `re` engine intact.
2. **`\[` and `\]` (Escaped brackets):** In regex syntax, `[abc]` means *"match `a`, `b`, or `c`"*. Putting `\` in front tells regex *"match a literal `[` or `]` character."*
3. **`(...)` (Capture group):** Without parentheses, `r"\[[a-zA-Z0-9_]+\]"` returns `['[doc_1]', '[doc_99]']` (including brackets). Wrapping the inner pattern in `(...)` tells `.findall()` to return **only** the captured IDs: `['doc_1', 'doc_99']`.
4. **`[a-zA-Z0-9_]+`**: Matches 1 or more (`+`) letters (`a-z`, `A-Z`), digits (`0-9`), or underscores (`_`).
5. **`re.compile(...)`**: Compiles the pattern once into `CITATION_RE` so calling `CITATION_RE.findall(text)` inside a loop or verifier function avoids re-parsing the regex every call.

### 1.2 Deduplicating While Preserving First-Seen Order
Suppose an answer says `"See [doc_2], [doc_1], and again [doc_2]."`:
- `set(matches)` removes the duplicate `"doc_2"`, **but sets have no guaranteed order**—`list(set(matches))` could return `['doc_1', 'doc_2']` instead of `['doc_2', 'doc_1']`!
- To keep **first-seen order**, pair a fast `seen` set with an `ordered` list:
```python
seen: set[str] = set()       # Note: `{}` creates an empty dict, so an empty set MUST use `set()`!
ordered: list[str] = []
for cid in CITATION_RE.findall(text):
    if cid not in seen:      # `in` on a set is O(1) instant lookup
        seen.add(cid)
        ordered.append(cid)
# Result: ['doc_2', 'doc_1']
```

### 1.3 Set Operations: Difference (`-`), Subset (`<=`), and Intersection (`&`)
Python `set` objects model mathematical sets cleanly:
```python
cited = {"doc_1", "doc_99"}
retrieved = {"doc_1", "doc_2"}

# 1. Set difference (`-`): elements in `cited` that are NOT in `retrieved`
fabricated = cited - retrieved         # {'doc_99'}

# 2. Set subset (`<=`): True only if EVERY cited ID is in `retrieved`
all_valid = cited <= retrieved         # False (because 'doc_99' is missing)

# 3. Set intersection (`&`): elements present in BOTH sets
shared = {"refunds", "days"} & {"refunds", "approved", "days"}  # {'refunds', 'days'}
```
Notice why `sorted(set(cited) - set(retrieved_chunks.keys()))` uses **`sorted(...)`**: printing a raw `set` can display items in arbitrary hash order, whereas `sorted(...)` always returns a predictable `list[str]` (great for clean logs and reliable unit tests!).

### 1.4 Lightweight Lexical Grounding (`{4,}`, Generator Join, Subtracting Tags)
Look closely at lines 47–53 of `example_18.py`:
```python
cited_text = " ".join(retrieved_chunks[cid].lower() for cid in set(cited))
cited_words = set(re.findall(r"[a-z0-9_]{4,}", cited_text))
answer_words = set(re.findall(r"[a-z0-9_]{4,}", answer.lower())) - set(cited)
overlap = answer_words & cited_words
```
Every detail here serves a specific purpose:
- **`set(cited)` in the generator**: Ensures each cited chunk is concatenated once even if the answer cites `[doc_1]` three times.
- **`{4,}` quantifier**: Matches only tokens of length `>= 4` (`"refunds"`, `"within"`, `"days"`), automatically ignoring short glue words (`"is"`, `"to"`, `"the"`, `"are"`).
- **`- set(cited)` on `answer_words`**: Strips citation IDs like `"doc_1"` out of `answer_words` (if a chunk's text happened to mention `"doc_1"`, we shouldn't count the tag itself as evidence!).
- **`len(overlap) < 2`**: Requires at least 2 shared 4+ character content words between the answer and its cited chunks.

### 1.5 Tuple Unpacking & Return Type `tuple[bool, str]`
Both `verify_grounded_answer` (`example_18.py`) and `verify_citations` (`exercise_18.py`) return a `(bool, str)` pair:
- First item (`bool`): `True` if verified, `False` if rejected.
- Second item (`str`): human-readable reason (used in logs, retries, or UI messages).
Callers unpack it cleanly in one line: `ok, verdict = verify_grounded_answer(draft, chunks)`.

---

## Part 2: Agentic AI Concepts Explained Simply

### 2.1 Three Hallucination Modes in RAG Agents
Even when you pass real retrieved chunks into an LLM's context window, unguarded models routinely fail in three ways:
1. **Unsupported claims (Zero citations):** *"Refunds are always approved immediately."* — No source tag at all, so users and auditors cannot verify it.
2. **Fabricated citations (Hallucinated IDs):** *"According to policy [doc_99], refunds take 90 days."* — `[doc_99]` was invented by the LLM and never appeared in `retrieved_chunks`!
3. **Mismatched / ungrounded citations (Real ID, fake claim):** *"Bananas grow in tropical climates [doc_1]."* — `[doc_1]` is a real retrieved ID (about refunds), but the claim has zero grounding in `[doc_1]`'s text!

### 2.2 The Deterministic Citation Verifier Gate
In legal, healthcare, finance, and support agents, you never trust an LLM to grade its own homework blindly. Instead, you place a **fast, deterministic Python verifier gate** right before returning the draft response to the user:
- **Cost:** Microseconds of CPU time and zero extra LLM tokens.
- **Action on pass (`ok=True`):** Deliver the verified answer with clickable citations.
- **Action on fail (`ok=False`):** Either feed the exact rejection reason (`verdict`) back to the LLM for one strict regeneration attempt, or safely refuse / escalate to a human.

---

## Part 3: Line-by-Line Walkthrough of `example_18.py`

Open [example_18.py](example_18.py) and trace its execution:

1. **Lines 14–22 (Setup & Compiled Regex):** Imports `re` and compiles `CITATION_RE = re.compile(r"\[([a-zA-Z0-9_]+)\]")` once at module load time.
2. **Lines 25–27 (`extract_citations`):** Calls `CITATION_RE.findall(text)` to return all citation IDs found inside `[...]`.
3. **Lines 30–57 (`verify_grounded_answer`):**
   - **Gate 1 (Lines 36–38):** Extracts `cited`; if empty (`if not cited`), returns `(False, "REJECTED: Answer contains no citations.")`.
   - **Gate 2 (Lines 41–43):** Computes `invalid = sorted(set(cited) - set(retrieved_chunks.keys()))`; if non-empty, returns `(False, f"REJECTED: Fabricated citation IDs {invalid}.")`.
   - **Gate 3 (Lines 47–55):** Joins cited chunks, extracts 4+ char tokens into `cited_words` and `answer_words` (minus `set(cited)`), intersects them with `&`, and rejects if `len(overlap) < 2`.
   - **Line 57 (Pass):** Returns `(True, f"VERIFIED (citations={sorted(set(cited))}, shared_terms={len(overlap)})")`.
4. **Lines 65–70 (`Part A — Simple Regex & Set Basics`):**
   - Extracts `['doc_1', 'doc_99']` from `"Enable retries [doc_1] and verify limits [doc_99]."`.
   - Prints `Unknown tags  : {'doc_99'}` via `set(found) - {"doc_1", "doc_2"}`.
5. **Lines 75–91 (`Part B — Citation Verifier Gate`):**
   - Evaluates 4 candidate answers against `chunks` (`doc_1` and `doc_2`):
     1. `"Refunds up to $100 are auto-approved within 14 days [doc_1]."` -> `VERIFIED (citations=['doc_1'], shared_terms=5)`
     2. `"Refunds are always approved immediately."` -> `REJECTED: Answer contains no citations.`
     3. `"According to policy [doc_99], refunds take 90 days."` -> `REJECTED: Fabricated citation IDs ['doc_99'].`
     4. `"Bananas grow in tropical climates [doc_1]."` -> `REJECTED: Answer is not grounded in cited chunk evidence.`

---

## Part 4: Step-by-Step Guide for `exercise_18.py`

Open [exercise_18.py](exercise_18.py) and implement the two functions:

1. **`extract_citations(text: str) -> list[str]`**
   - Extract matches with `re.findall(r"\[([a-zA-Z0-9_]+)\]", text)`.
   - Deduplicate while keeping order of first appearance:
     ```python
     seen: set[str] = set()
     ordered: list[str] = []
     for cid in re.findall(r"\[([a-zA-Z0-9_]+)\]", text):
         if cid not in seen:
             seen.add(cid)
             ordered.append(cid)
     return ordered
     ```
2. **`verify_citations(answer: str, retrieved_ids: set[str]) -> tuple[bool, str]`**
   - Call `cited = extract_citations(answer)`.
   - If `not cited`: return `(False, "Missing citations")`.
   - Compute `unknown = set(cited) - retrieved_ids` (note `retrieved_ids` is already a `set[str]`, unlike `example_18.py`'s `dict`!).
   - If `unknown`: return `(False, f"Fabricated citations: {sorted(unknown)}")`.
   - Otherwise return `(True, "OK")`.
3. **What `run_checks()` verifies:**
   - `"See [doc_2], [doc_1], and again [doc_2]."` -> `["doc_2", "doc_1"]` (deduplicated, order kept).
   - `"No tags here."` -> `[]`.
   - Valid `[doc_1]` against `{"doc_1", "doc_2"}` -> `(True, "OK")`.
   - Missing citations -> `ok2 is False` and `"Missing"` in message.
   - Fabricated `[doc_9]` -> `ok3 is False` and `"doc_9"` in message.

Run both files to verify:
```bash
python module_06_persistence_and_hybrid_rag/lessons/lesson_18_grounding_and_citation_verification/example_18.py
python module_06_persistence_and_hybrid_rag/lessons/lesson_18_grounding_and_citation_verification/exercise_18.py
```

---

## Common Pitfalls

1. **Forgetting to escape `[` and `]`:** `r"[a-zA-Z0-9_]+"` matches plain words instead of `[tag]` citations! Literal brackets require `\[` and `\]`.
2. **Writing `list(set(matches))` to deduplicate:** `set` destroys insertion order, causing `"See [doc_2], [doc_1], and again [doc_2]."` to fail order-sensitive checks.
3. **Creating an empty set with `{}`:** In Python, `{}` is an empty **`dict`**, not a `set`! Always write `seen: set[str] = set()`.
4. **Checking only citation syntax without checking `retrieved_ids`:** Lets hallucinated tags like `[doc_99]` pass right through.

### Quick Check Questions
1. In `r"\[([a-zA-Z0-9_]+)\]"`, what do the parentheses `(...)` do? *(Answer: They define a capture group so `.findall()` returns only the ID inside the brackets, without `[` and `]`.)*
2. Why do we write `r"\[..."` as a raw string instead of `"\[..."`? *(Answer: Raw strings tell Python not to interpret backslashes as string escape sequences, keeping regex patterns clean and warning-free.)*
3. Why does `verify_grounded_answer` check lexical overlap (`answer_words & cited_words`) in addition to valid citation IDs? *(Answer: To catch answers that attach a real retrieved ID like `[doc_1]` to a completely unrelated or ungrounded claim.)*
4. How do you remove duplicate citation IDs while preserving the order in which they first appeared? *(Answer: Track seen IDs in a `set` and append each unseen ID to a `list`.)*
5. What does `set(cited) - retrieved_ids` return when `cited = ["doc_1", "doc_9"]` and `retrieved_ids = {"doc_1", "doc_2"}`? *(Answer: `{"doc_9"}`, the set of fabricated citation IDs not present in `retrieved_ids`.)*
