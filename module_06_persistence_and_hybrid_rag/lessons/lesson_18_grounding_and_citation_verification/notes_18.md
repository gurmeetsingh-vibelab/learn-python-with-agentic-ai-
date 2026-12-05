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
| **`set()` vs `{}`** | In Python, `{}` creates an empty **`dict`**, so an empty set **must** be created with `set()`. | `seen: set[str] = set()` |
| **Order-Preserving Deduplication** | Removing duplicates by tracking seen items in a `set` (`seen.add(cid)`) while appending unseen items to a `list` (unlike `list(set(x))`, which scrambles order). | `if cid not in seen: seen.add(cid); ordered.append(cid)` |
| **Lexical Grounding** | Checking that a draft answer shares real content words with the actual chunks it cites, catching valid-looking tags attached to unrelated claims. | `len(answer_words & cited_words) >= 2` |
| **`dict.keys()` & `sorted()`** | `.keys()` exposes all chunk IDs in `retrieved_chunks`; `sorted(...)` turns an unordered `set` into a deterministic alphabetically sorted `list`. | `sorted(set(cited) - set(retrieved_chunks.keys()))` |
| **`tuple[bool, str]` & `set[str]`** | Type hints: `tuple[bool, str]` means a 2-item `(ok, message)` verdict pair; `set[str]` means an unordered collection of unique strings. | `def verify_citations(...) -> tuple[bool, str]:` |
| **`UPPER_SNAKE_CASE` Constant** | Python naming convention for module-level constants whose value should never be reassigned at runtime. | `CITATION_RE = re.compile(...)` |
| **F-Strings (`f"..."`)** | Formatted string literals that embed Python expressions inside `{...}` directly in a string. | `f"Fabricated citations: {sorted(unknown)}"` |

---

## Part 1: Core Python — Every Concept & Syntax Used in Lesson 18

### 1.1 Dissecting the Citation Regex (`re.compile`, `r"..."`, `\[`, `(...)`)
Regular expressions (**regex**) let you extract structured tags like `[doc_1]` from free-form LLM text. Let's read every single character of `CITATION_RE` from left to right:

```python
import re

CITATION_RE = re.compile(r"\[([a-zA-Z0-9_]+)\]")
text = "Enable retries [doc_1] and verify limits [doc_99]."
print(CITATION_RE.findall(text))  # ['doc_1', 'doc_99']
```

1. **`r"..."` (Raw string):** In ordinary Python strings, `\n` means newline and `\t` means tab, and `\[` triggers a `SyntaxWarning` in modern Python. Putting `r` before the quotes disables Python's string escaping so backslashes reach the `re` engine intact.
2. **`\[` and `\]` (Escaped square brackets):** In regex syntax, unescaped `[abc]` means *"match any one character from `a`, `b`, or `c`."* Putting `\` in front tells regex *"match a literal `[` or `]` character."*
3. **`(...)` (Capture group):** Without parentheses, `r"\[[a-zA-Z0-9_]+\]"` would return `['[doc_1]', '[doc_99]']` (including the brackets). Wrapping the inner pattern in `(...)` tells `.findall()` to return **only** the captured IDs: `['doc_1', 'doc_99']`.
4. **`[a-zA-Z0-9_]+`**: A character class matching 1 or more (`+`) uppercase/lowercase letters (`a-z`, `A-Z`), digits (`0-9`), or underscores (`_`).
5. **`re.compile(...)`**: Compiles the pattern once at module load time into `CITATION_RE` (`UPPER_SNAKE_CASE` convention for constants) so repeated `.findall(text)` calls don't re-parse the regex string.

### 1.2 Deduplicating While Preserving First-Seen Order (`set()` vs `{}`)
Suppose an answer says `"See [doc_2], [doc_1], and again [doc_2]."`:
- `set(matches)` removes the duplicate `"doc_2"`, **but Python sets have no guaranteed order**—`list(set(matches))` could return `['doc_1', 'doc_2']` instead of `['doc_2', 'doc_1']`!
- To keep **first-seen order**, pair a fast `seen` set with an `ordered` list:

```python
seen: set[str] = set()       # `{}` creates an empty dict, so an empty set MUST use `set()`!
ordered: list[str] = []
for cid in CITATION_RE.findall(text):
    if cid not in seen:      # `in` on a set is O(1) instant lookup
        seen.add(cid)
        ordered.append(cid)
# Result: ['doc_2', 'doc_1']
```

### 1.3 Set Operations: Difference (`-`), Subset (`<=`), and Intersection (`&`)
Python `set` objects model mathematical sets directly:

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

Notice why `sorted(set(cited) - set(retrieved_chunks.keys()))` wraps the difference in **`sorted(...)`**: printing a raw `set` can display items in arbitrary hash order, whereas `sorted(...)` always returns a deterministic `list[str]` (essential for clean logs and reliable unit tests).

### 1.4 Lightweight Lexical Grounding (`{4,}`, Generator Join, Subtracting Tags)
Look closely at how `verify_grounded_answer` checks whether an answer's claims actually match the text of the chunks it cited:

```python
cited_text = " ".join(retrieved_chunks[cid].lower() for cid in set(cited))
cited_words = set(re.findall(r"[a-z0-9_]{4,}", cited_text))
answer_words = set(re.findall(r"[a-z0-9_]{4,}", answer.lower())) - set(cited)
overlap = answer_words & cited_words
```

Every detail here serves a specific purpose:
- **`set(cited)` in the generator**: Ensures each cited chunk is concatenated once even if the answer cites `[doc_1]` three times.
- **`{4,}` quantifier**: Matches only tokens of length `>= 4` (`"refunds"`, `"within"`, `"days"`), automatically filtering out tiny glue words (`"is"`, `"to"`, `"the"`, `"are"`).
- **`- set(cited)` on `answer_words`**: Strips citation IDs like `"doc_1"` out of `answer_words` so the citation tag itself never counts as evidence.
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

### 2.2 Example 1: Deterministic 3-Gate Citation Verifier
In legal, healthcare, finance, and support agents, you never trust an LLM to grade its own homework blindly. Instead, you place a **fast, deterministic Python verifier gate** right before returning the draft response:

```python
import re

CITATION_RE = re.compile(r"\[([a-zA-Z0-9_]+)\]")

def verify(answer: str, chunks: dict[str, str]) -> tuple[bool, str]:
    cited = CITATION_RE.findall(answer)
    if not cited:
        return (False, "REJECTED: Missing citations")
    invalid = sorted(set(cited) - set(chunks.keys()))
    if invalid:
        return (False, f"REJECTED: Fabricated IDs {invalid}")
    cited_text = " ".join(chunks[cid].lower() for cid in set(cited))
    cited_words = set(re.findall(r"[a-z0-9_]{4,}", cited_text))
    answer_words = set(re.findall(r"[a-z0-9_]{4,}", answer.lower())) - set(cited)
    overlap = answer_words & cited_words
    if len(overlap) < 2:
        return (False, "REJECTED: Ungrounded claim")
    return (True, f"VERIFIED ({len(overlap)} shared terms)")

chunks = {"doc_1": "Enterprise refunds over $100 require finance manager approval."}
for draft in [
    "Enterprise refunds over $100 require finance manager approval [doc_1].",
    "Enterprise refunds are instant [doc_99].",
    "The weather is sunny today [doc_1].",
]:
    print(verify(draft, chunks))
```

Output:
```text
(True, 'VERIFIED (7 shared terms)')
(False, "REJECTED: Fabricated IDs ['doc_99']")
(False, 'REJECTED: Ungrounded claim')
```

### 2.3 Example 2: Self-Correction Retry Loop When a Draft Fails Verification
When the verifier rejects a draft (`ok=False`), a production agent feeds the exact rejection reason (`feedback`) back to the LLM for one strict regeneration attempt before refusing or escalating:

```python
import re

CITATION_RE = re.compile(r"\[([a-zA-Z0-9_]+)\]")

def gate(answer: str, retrieved: set[str]) -> tuple[bool, str]:
    cited = CITATION_RE.findall(answer)
    if not cited:
        return (False, "Add at least one [chunk_id] citation.")
    unknown = sorted(set(cited) - retrieved)
    if unknown:
        return (False, f"Remove unknown citations: {unknown}")
    return (True, "OK")

retrieved = {"policy_0", "runbook_1"}
drafts = [
    "Restart edge workers when ERR_503 spikes.",
    "Restart edge workers when ERR_503 spikes [runbook_1].",
]
for attempt, draft in enumerate(drafts, start=1):
    ok, feedback = gate(draft, retrieved)
    print(f"Attempt {attempt}: ok={ok} | {feedback}")
    if ok:
        print("Final answer:", draft)
        break
```

Output:
```text
Attempt 1: ok=False | Add at least one [chunk_id] citation.
Attempt 2: ok=True | OK
Final answer: Restart edge workers when ERR_503 spikes [runbook_1].
```

---

## Practice: Run the Example & Exercise

1. **Run the complete worked example** (regex extraction, set difference, and the 3-gate anti-hallucination verifier):
   ```bash
   python module_06_persistence_and_hybrid_rag/lessons/lesson_18_grounding_and_citation_verification/example_18.py
   ```
   Observe how Part A extracts `[doc_1]` and `[doc_99]` and flags `{'doc_99'}`, while Part B tests 4 candidate answers through all 3 verification gates.

2. **Complete the exercise** in [exercise_18.py](exercise_18.py):
   - Implement `extract_citations(text)` to extract unique `[chunk_id]` tags while preserving first-seen order (`seen` set + `ordered` list).
   - Implement `verify_citations(answer, retrieved_ids)` to reject missing citations and fabricated IDs using set difference (`-`).
   - Verify your solution with the built-in `assert` checks:
     ```bash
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
