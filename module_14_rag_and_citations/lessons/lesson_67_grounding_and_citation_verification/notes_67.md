# Lesson 67: Grounding & Citation Verification

**Lesson Goal:** Use Python's `re` module (raw strings `r"..."`, `re.findall`, capture groups `(...)`, `re.split`) to extract `[doc_id]` / `[chunk_id]` citations from draft answers, verify every claim matches its cited retrieved chunk (including exact numbers!), compute a faithfulness score, and return a safe refusal when ungrounded.  
**Estimated Time:** 35–40 minutes  
**Prerequisites:** Modules 01–13 (sets, `issubset`, dicts, dataclasses, string `.strip()` / `.lower()`) & Lessons 63–66

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **`import re`** | Python's built-in regular expression module for pattern matching. | Super-powered Ctrl+F with wildcards and rules. | `re.compile(r"\[([A-Z0-9-]+)\]")` |
| **Raw string (`r"..."`)** | String where backslashes `\` stay literal instead of acting as escape codes. | Telling Python "hands off my backslashes!" | `len(r"\n") == 2` |
| **Capture group `(...)`** | Parentheses inside a regex telling `re.findall` to return *only* the inner piece. | Highlighting the ticket number *inside* square brackets. | `re.findall(r"\[([A-Z0-9-]+)\]", s)` |
| `re.findall(pat, text)` | Returns a list of every match (or captured group) in `text`. | Sweeping a highlighter across the whole paragraph. | `CITATION_RE.findall(draft)` |
| **Grounding** | Ensuring every claim in an answer is backed by retrieved source text. | Fact-checking a journalist's quotes against audio recordings. | `grounded = faithfulness >= 1.0` |
| **Hallucinated citation** | A plausible-looking ID like `[POL-999]` that was never in retrieved context. | Footnoting a book you made up on the spot. | `invalid = [c for c in cids if c not in src]` |
| **Faithfulness score** | Fraction of claim sentences supported by valid cited chunks (`0.0`–`1.0`). | Percentage of exam answers actually backed by the open book. | `supported_count / len(sentences)` |
| **Safe refusal** | Refusing to guess when verification fails, returning a clear fallback message. | Saying "I can't verify that" instead of fabricating a rule. | `return draft if grounded else SAFE_REFUSAL` |

---

## Part 1: Core Python — Step by Step

### 1.1 Why Raw Strings `r"..."` Are Mandatory for Regex
In a normal string, `"\n"` is a single newline character. In a raw string `r"\n"`, it is the two literal characters `\` and `n` that regex engines expect:

```python
print(len(r"\n"), len("\n"))
```

**Exact output:**
```text
2 1
```

Always prefix regex patterns with `r"..."`—otherwise sequences like `\d`, `\s`, `\b`, or `\[` either break silently or trigger `SyntaxWarning` in Python 3.12+.

### 1.2 Extracting Citations with `re.findall` and Capture Groups
Our citation pattern is:

```python
r"\[([A-Z0-9-]+(?:#c\d+)?)\]"
```

Piece by piece:
- `\[` and `\]`: match literal square brackets `[` and `]` (escaped because unescaped `[...]` starts a character class!).
- `(...)`: capture group so `re.findall` strips the brackets and returns just the ID.
- `[A-Z0-9-]+`: one or more uppercase letters, digits, or hyphens (e.g., `POL-104`, `RB-AUTH`).
- `(?:#c\d+)?`: *optional* non-capturing group `(?:...)` for a chunk suffix like `#c0` or `#c12`.

```python
import re

print(re.findall(r"\[([A-Z0-9-]+(?:#c\d+)?)\]", "See [POL-104#c0] and [RB-AUTH]."))
```

**Exact output:**
```text
['POL-104#c0', 'RB-AUTH']
```

### 1.3 Catching Altered Numbers & Dollar Amounts
Word overlap alone has a classic trap! Compare:
- Source: `"Refunds of $500 require finance director approval."`
- Hallucination: `"Refunds of $1000 require finance director approval [POL-104#c0]."`

Word overlap is **`0.80` (80%)**—dangerously high! Yet the dollar figure **doubled**! Extracting numbers separately and requiring `claim_nums.issubset(source_nums)` catches this instantly:

```python
import re

print(re.findall(r"\$?\d+", "Refunds of $500 take 2 days."))
```

**Exact output:**
```text
['$500', '2']
```

### 1.4 Splitting Draft Answers into Sentences
A lookbehind `(?<=[.!?])\s+` splits on whitespace *right after* sentence-ending punctuation without deleting the period:

```python
import re

print(re.split(r"(?<=[.!?])\s+", "First rule. Second rule!"))
```

**Exact output:**
```text
['First rule.', 'Second rule!']
```

---

## Part 2: Agentic AI Connection

Great retrieval (Lessons 63–66) reduces hallucinations—**it does not eliminate them**. An LLM given the right chunk can still:
1. **Mutate a number:** Change `$500` to `$1000`, or `7 days` to `30 days`.
2. **Invent a fake citation:** Emit `[POL-999]` because it looks like a valid company policy ID.
3. **Slip in an uncited claim:** Mix one grounded sentence with one fabricated bonus sentence.

Placing a deterministic `verify_answer()` guardrail *between the LLM and the user* turns trust from "hope the prompt works" into an auditable contract:
- **Every sentence** must carry at least one citation.
- **Every citation** must exist in the retrieved context for *that* request.
- **Every number and key term** must be supported by the cited chunk text.
- If **any** check fails, the copilot swaps the draft for `SAFE_REFUSAL` and logs `invalid_citations` and `unsupported_claims` for debugging.

---

## Part 3: Line-by-Line Walkthrough of `example_67.py`

1. **Regexes & constants (lines 15–26):** Precompiles `CITATION_RE` and `WORD_RE`, defines `STOP_WORDS`, and stores `SAFE_REFUSAL`.
2. **`RetrievedChunk` & `VerificationReport` (lines 30–43):** Immutable result contracts carrying `faithfulness`, `grounded`, `citations_found`, `invalid_citations`, `unsupported_claims`, and `final_answer`.
3. **`extract_citations(...)` (lines 46–54):** Calls `CITATION_RE.findall(text)` and deduplicates IDs while preserving first-seen order.
4. **`_content_terms` & `_numbers` (lines 57–64):** Strip `[...]` citation tags first (so `POL-104` doesn't pollute claim numbers!), then extract content words/numbers.
5. **`verify_answer(...)` (lines 67–129):** Builds both `by_chunk_id` and `by_doc_id` lookup maps, flags any `invalid_citations`, splits the draft into sentences, verifies each sentence has valid citations, checks `nums_ok` and `overlap >= min_overlap`, computes `faithfulness`, and swaps ungrounded drafts for `SAFE_REFUSAL`.
6. **`main()` (lines 132–173):** Tests three drafts against two retrieved chunks: a grounded answer, a hallucinated `$1000` + fake `[POL-999]` draft, and an uncited claim.

**Verified output from `example_67.py`:**
```text
=== Grounded draft ===
  citations_found:   ['POL-104#c0', 'POL-301']
  invalid_citations: []
  faithfulness:      1.0
  grounded:          True
  final_answer:      Refunds of $500 or more require finance director approval [POL-104#c0]. Report a stolen laptop to security immediately [POL-301].

=== Hallucinated number & fake citation ===
  citations_found:   ['POL-104#c0', 'POL-999']
  invalid_citations: ['POL-999']
  faithfulness:      0.0
  grounded:          False
  unsupported:
    - Low support (overlap=0.80, nums_ok=False): Refunds of $1000 require finance approval [POL-104#c0].
    - Unknown citation ID in: Employees also get unlimited travel upgrades [POL-999].
  final_answer:      I cannot verify a complete answer from the retrieved policy documents. Please consult the owning team or broaden your search.

=== Uncited claim ===
  citations_found:   []
  invalid_citations: []
  faithfulness:      0.0
  grounded:          False
  unsupported:
    - Missing citation: Refunds of $500 or more require finance director approval.
  final_answer:      I cannot verify a complete answer from the retrieved policy documents. Please consult the owning team or broaden your search.
```

Look closely at line 1 of `unsupported`: `overlap=0.80, nums_ok=False`! Without the numeric subset check, that `$1000` hallucination would have sailed straight past a word-overlap guard.

---

## Part 4: Common Errors & Fixes

All four outputs below were reproduced verbatim on Python 3.12.16:

### 1. Forgetting to escape `[` and `]` (turns brackets into a character range!)
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/re/__init__.py", line 228, in compile
    return _compile(pattern, flags)
           ^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/re/__init__.py", line 307, in _compile
    p = _compiler.compile(pattern, flags)
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/re/_compiler.py", line 750, in compile
    p = _parser.parse(p, flags)
        ^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/re/_parser.py", line 979, in parse
    p = _parse_sub(source, state, flags & SRE_FLAG_VERBOSE, 0)
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/re/_parser.py", line 460, in _parse_sub
    itemsappend(_parse(source, state, verbose, nested + 1,
                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/re/_parser.py", line 617, in _parse
    raise source.error(msg, len(this) + 1 + len(that))
re.error: bad character range L-1 at position 3
```
**Fix:** Escape literal brackets with `\[` and `\]` inside a raw string: `r"\[([A-Z0-9-]+)\]"`.

### 2. Unclosed capture group parenthesis `(`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/re/__init__.py", line 228, in compile
    return _compile(pattern, flags)
           ^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/re/__init__.py", line 307, in _compile
    p = _compiler.compile(pattern, flags)
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/re/_compiler.py", line 750, in compile
    p = _parser.parse(p, flags)
        ^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/re/_parser.py", line 979, in parse
    p = _parse_sub(source, state, flags & SRE_FLAG_VERBOSE, 0)
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/re/_parser.py", line 460, in _parse_sub
    itemsappend(_parse(source, state, verbose, nested + 1,
                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/re/_parser.py", line 864, in _parse
    raise source.error("missing ), unterminated subpattern",
re.error: missing ), unterminated subpattern at position 2
```
**Fix:** Pair every `(` with a matching `)` and compile patterns at module level so syntax bugs fail immediately on import.

### 3. Calling `.group(1)` when `re.search()` returned `None`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
AttributeError: 'NoneType' object has no attribute 'group'
```
**Fix:** Always guard with `if m is not None:` (or use `re.findall()`, which safely returns `[]` when nothing matches).

### 4. Calling `.group(1)` on a regex with no capture group `(...)`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
IndexError: no such group
```
**Fix:** Use `m.group(0)` for the whole match, or add parentheses `(...)` around the piece you want to capture.

---

## Part 5: Quick Check Quiz & Mini Challenge

1. **Why do we write `r"\[([A-Z0-9-]+)\]"`, with `r` before the quote and backslashes before `[` and `]`?**
   <details><summary>Show Answer</summary>The <code>r</code> raw-string prefix keeps backslashes literal for the regex engine, and <code>\[</code> / <code>\]</code> match literal brackets instead of starting a character class.</details>

2. **What does the `(?:...)` syntax mean in `(?:#c\d+)?`?**
   <details><summary>Show Answer</summary>A <strong>non-capturing group</strong>—it groups <code>#c\d+</code> so <code>?</code> makes the whole chunk suffix optional, without turning <code>re.findall()</code> results into tuples.</details>

3. **Why does `_numbers()` strip citation tags `[POL-104#c0]` *before* extracting numbers?**
   <details><summary>Show Answer</summary>So ID digits like <code>104</code> and <code>0</code> inside the citation tag are not mistaken for numeric claims in the sentence.</details>

4. **How did `verify_answer` catch `"Refunds of $1000 require finance approval [POL-104#c0]."` despite 80% word overlap?**
   <details><summary>Show Answer</summary>The numeric subset check (<code>claim_nums.issubset(source_nums)</code>) failed because <code>'$1000'</code> was not present in the source chunk (which only had <code>'$500'</code>).</details>

5. **What happens when `verify_answer` finds zero retrieved chunks or an uncited sentence?**
   <details><summary>Show Answer</summary><code>faithfulness</code> drops below <code>min_faithfulness</code>, <code>grounded</code> becomes <code>False</code>, and <code>final_answer</code> is replaced with <code>SAFE_REFUSAL</code>.</details>

### Mini Extension Challenge
Add a **span snippet check** to `example_67.py` that returns the best-matching exact substring from the cited chunk alongside each verified sentence so a UI can highlight the exact proof quote in green.

---

## Run Commands

Run from the repository root (`learn-python-with-agentic-ai-`):

```bash
python3 module_14_rag_and_citations/lessons/lesson_67_grounding_and_citation_verification/example_67.py
python3 module_14_rag_and_citations/lessons/lesson_67_grounding_and_citation_verification/exercise_67.py
python3 module_14_rag_and_citations/lessons/lesson_67_grounding_and_citation_verification/solution_67.py
```
