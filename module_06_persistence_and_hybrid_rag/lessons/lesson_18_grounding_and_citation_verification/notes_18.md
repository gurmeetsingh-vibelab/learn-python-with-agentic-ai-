# Lesson 18: Regex, Sets & Citation Grounding Verification

---

## Part 1: Core Python — Regular Expressions (`re`) & Lexical Grounding

### 1.1 Pattern Matching with `re.compile` & `re.findall`
Regular expressions (**regex**) match structured patterns inside text. Let's dissect the citation pattern `r"\[([a-zA-Z0-9_]+)\]"`:
- `r"..."` (**raw string**): Tells Python not to interpret backslashes like `\n`—essential for regex!
- `\[` and `\]`: Match literal `[` and `]` characters (without `\`, brackets define a character set!).
- `(...)`: **Capture group**—tells `re.findall()` to return just the inner ID (e.g. `doc_1`), not the brackets.
- `[a-zA-Z0-9_]+`: One or more letters, digits, or underscores.

```python
import re

CITATION_RE = re.compile(r"\[([a-zA-Z0-9_]+)\]")
text = "Restart worker [doc_1] and inspect DB pool [doc_3]."
print(CITATION_RE.findall(text))   # ['doc_1', 'doc_3']
```
*(Compiling once with `re.compile(...)` makes repeated matching faster and keeps patterns reusable.)*

### 1.2 Deduplicating While Preserving Order
`set(citations)` removes duplicates, **but** scrambles order! To preserve first-seen order:
```python
seen: set[str] = set()
ordered: list[str] = []
for cid in CITATION_RE.findall(text):
    if cid not in seen:
        seen.add(cid)
        ordered.append(cid)
```

### 1.3 Validating Citations & Grounding with Sets
```python
cited = {"doc_1", "doc_99"}
retrieved = {"doc_1", "doc_2"}

fabricated = cited - retrieved    # {'doc_99'} -> Hallucinated source!
```
Even if a citation ID *exists*, what if the sentence says `"Bananas grow in tropics [doc_1]"` when `doc_1` is about refund policies? Comparing meaningful words (`len >= 4`) between the draft answer and cited chunks catches mismatched/ungrounded citations too!

---

## Part 2: Why This Matters in Agentic AI

In legal, healthcare, finance, and enterprise ops copilots, an unverified RAG answer is a liability. LLMs frequently exhibit two hallucination modes even with retrieved docs in context:
1. **Unsupported claims:** Stating facts with zero citations (`"Refunds always take 90 days."`).
2. **Fabricated citations:** Inventing plausible tags (`[doc_99]`) that were never in the retrieved chunks!

Adding a deterministic **Citation Verifier Gate** before returning the final response catches both immediately—allowing the agent to either regenerate with strict instructions or safely refuse when evidence is missing.

---

## Part 3: Walkthrough of `example_18.py`

In [example_18.py](example_18.py):
1. **Part A (`Simple Regex & Set Basics`):** Extracts `['doc_1', 'doc_99']` via `CITATION_RE.findall(...)` and spots `{'doc_99'}` via set subtraction.
2. **Part B (`Citation Verifier Gate`):**
   - Tests 4 candidate answers against `chunks = {"doc_1": ..., "doc_2": ...}`:
     - Answer 1 (`"...auto-approved within 14 days [doc_1]."`): passes all 3 checks (`VERIFIED`, `shared_terms=5`).
     - Answer 2 (no `[...]`): rejected (`Missing citations`).
     - Answer 3 (`[doc_99]`): rejected (`Fabricated citation IDs ['doc_99']`).
     - Answer 4 (`"Bananas grow in tropical climates [doc_1]."`): has a valid ID, yet fails lexical grounding (`shared_terms < 2` -> `REJECTED: Answer is not grounded`)!

---

## Part 4: Guide for `exercise_18.py`

In [exercise_18.py](exercise_18.py), implement two functions:

1. **`extract_citations(text)`**
   - Find all matches with `re.findall(r"\[([a-zA-Z0-9_]+)\]", text)`.
   - Deduplicate while keeping order of first appearance using a `seen` set + result list.

2. **`verify_citations(answer, retrieved_ids)`**
   - Extract `cited = extract_citations(answer)`.
   - If `not cited`: return `(False, "Missing citations")`.
   - Compute `unknown = set(cited) - retrieved_ids`.
   - If `unknown`: return `(False, f"Fabricated citations: {sorted(unknown)}")`.
   - Return `(True, "OK")`.

Run both files:
```bash
python module_06_persistence_and_hybrid_rag/lessons/lesson_18_grounding_and_citation_verification/example_18.py
python module_06_persistence_and_hybrid_rag/lessons/lesson_18_grounding_and_citation_verification/exercise_18.py
```

---

## Common Pitfalls

1. **Unescaped `[` and `]` in regex:** `r"[a-z]+"` matches lowercase letters, NOT square brackets! Literal square brackets must be written `\[` and `\]`.
2. **Using non-raw strings (`"\\["` vs `r"\["`):** Always prefix regex patterns with `r"..."` so backslashes stay clean and readable.
3. **Only checking that `[doc_...]` exists without checking `retrieved_ids`:** Allows hallucinated IDs like `[doc_99]` to slip past!

### Quick Check Questions
1. In `r"\[([a-zA-Z0-9_]+)\]"`, what do the parentheses `( ... )` do? *(Answer: Create a capture group so `re.findall` returns only the ID inside the brackets.)*
2. Why does `verify_grounded_answer` check lexical overlap in addition to valid citation IDs? *(Answer: To catch cases where a real citation ID is attached to an unrelated/ungrounded claim.)*
3. How do you deduplicate a list of citations without losing their original order? *(Answer: Track seen IDs in a `set` while appending unseen IDs to a `list`.)*
