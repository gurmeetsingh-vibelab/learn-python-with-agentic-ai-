# Lesson 18: Core Python — Regex, Sets & Citation Grounding Verification

---

## Part 1: Core Python — Regular Expressions (`re`) & Set Verification

### Extracting Structured Patterns with `re.findall()`
Regular expressions (**regex**) find text matching a pattern—such as `[doc_1]` or `[kb_42]` citations inside an answer:

```python
import re

text = "Restart the worker [doc_1] and verify pool size [doc_3]."
citations = re.findall(r"\[([a-zA-Z0-9_]+)\]", text)
print(citations)  # ['doc_1', 'doc_3']
```
Notice the parentheses `( ... )` inside the pattern capture just the ID (`doc_1`) without the surrounding square brackets!

### Comparing Extracted Citations Against Allowed Sources (`set`)
Once you have extracted cited IDs, Python **`set` subtraction (`-`)** immediately catches **fabricated citations**:
```python
cited = {"doc_1", "doc_99"}
retrieved = {"doc_1", "doc_3"}
fabricated = cited - retrieved  # {'doc_99'} -> NOT in retrieved docs!
```

---

## Part 2: Why This Matters in Agentic AI

Even when RAG retrieves the right documents, an LLM can still:
1. Make claims **without any citation**, or
2. Hallucinate a plausible-looking citation like `[doc_99]` that was never retrieved!

Enterprise compliance and legal/ops copilots add a **Citation Verifier** gate before returning any response to the user:
- Check that every sentence/claim cites at least one source,
- Check that **every** cited ID actually exists in the retrieved chunk IDs (`cited <= retrieved`),
- Check lexical overlap (grounding) between the claim and its cited chunk!
If verification fails, the agent either **regenerates** with strict feedback or **refuses/escalates** safely.

---

## Part 3: Walkthrough of `example_18.py`

In [example_18.py](example_18.py):
1. **Part A (Simple Basics):** Uses `re.findall()` to extract `[doc_X]` tags from a string and `set` subtraction to spot unknown tags.
2. **Part B (Grounding & Citation Verifier):**
   - `verify_grounded_answer(answer, retrieved_chunks)` checks 3 conditions:
     1. At least one citation is present.
     2. Zero fabricated citations (`cited - valid_ids == set()`).
     3. Answer shares meaningful keywords with the cited chunks (basic grounding check).
   - Tests a well-grounded answer, an uncited answer, and a fabricated-citation answer!

---

## Part 4: Guide for `exercise_18.py`

Open [exercise_18.py](exercise_18.py) and implement:
1. `extract_citations(text)`:
   - Use `re.findall(r"\[([a-zA-Z0-9_]+)\]", text)` and return unique IDs preserving first-seen order.
2. `verify_citations(answer, retrieved_ids)`:
   - Extract `cited = extract_citations(answer)`.
   - If `not cited`: return `(False, "Missing citations")`.
   - Find `unknown = sorted(set(cited) - retrieved_ids)`. If `unknown`: return `(False, f"Fabricated citations: {unknown}")`.
   - Otherwise return `(True, "OK")`.

Run `example_18.py` and `exercise_18.py`:
```bash
python module_06_persistence_and_hybrid_rag/lessons/lesson_18_grounding_and_citation_verification/example_18.py
python module_06_persistence_and_hybrid_rag/lessons/lesson_18_grounding_and_citation_verification/exercise_18.py
```

---

## Common Pitfalls

1. **Forgetting to escape `[` and `]` in regex:** Inside regex, `[abc]` means *"character class a, b, or c"*! Literal brackets MUST be escaped as `\[` and `\]`.
2. **Checking only `len(cited) > 0`:** Checking count alone misses `[doc_999]` when only `doc_1` was retrieved. Always check subset membership (`set(cited) <= retrieved_ids`).

### Quick Check Questions
1. Why must `[` and `]` be escaped as `\[` and `\]` in a regex pattern?
2. How does `set(cited) - set(retrieved)` detect hallucinated citations?
3. What should an agent do when the Citation Verifier rejects a draft answer?
