# Lesson 31: Comprehensions & Transforms

**Lesson Goal:** Transform and filter collections cleanly using list, dict, and set comprehensions, evaluate budgets with inline generator expressions inside `sum()`, `any()`, and `all()`, and know when to fall back to a readable `for` loop.  
**Estimated Time:** 30 minutes  
**Prerequisites:** Lessons 27–30 (functions, `lambda`, `sorted()`), Module 04 (`for` loops), Module 05 (lists, dicts, sets)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **List comprehension** | Builds a new list in one readable line from an iterable. | Assembly line transforming raw boxes into labeled ones. | `[t.strip().lower() for t in tags]` |
| **Filter clause (`if`)** | Keeps only items matching a condition inside a comprehension. | A sieve letting only large pebbles pass through. | `[o for o in obs if o["priority"] >= 2]` |
| **Dict comprehension** | Builds a new dictionary `{key: value for ...}` in one line. | Building a quick index card file. | `{o["id"]: len(o["text"]) for o in obs}` |
| **Set comprehension** | Builds a unique-items set `{expr for ...}` in one line. | Collecting unique stamps from passports. | `{o["service"] for o in obs}` |
| **Generator expression** | Lazy `(expr for ...)` inside `sum()`, `any()`, or `all()` (no temporary list!). | Counting coins one by one without dumping them on a second table. | `sum(len(m["text"]) // 4 for m in msgs)` |
| **Readability rule** | If logic needs multiple steps or deep nesting, use a normal `for` loop. | Splitting a run-on sentence into clear bullet points. | `for obs in sorted(kept, ...):` |

---

## Part 1: Core Python — Step by Step

### 1.1 List comprehensions (with optional `if` filter)
Pattern: `[expression for item in iterable if condition]`
```python
raw = ["  503 ", "", "Checkout", "   "]
clean = [tag.strip().lower() for tag in raw if tag.strip() != ""]
print(clean)
```
Output:
```text
['503', 'checkout']
```

### 1.2 Dict and set comprehensions
Use `{key: val for ...}` for dicts and `{val for ...}` for sets:
```python
items = [{"id": "O1", "svc": "api"}, {"id": "O2", "svc": "api"}, {"id": "O3", "svc": "db"}]
id_to_svc = {x["id"]: x["svc"] for x in items}
unique_svcs = {x["svc"] for x in items}
print(id_to_svc)
print(sorted(unique_svcs))
```
Output:
```text
{'O1': 'api', 'O2': 'api', 'O3': 'db'}
['api', 'db']
```

### 1.3 Inline generator expressions with `sum()`, `any()`, `all()`
Notice you do **not** need extra `[...]` brackets inside `sum()`, `any()`, or `all()` — Python streams one item at a time:
```python
obs = [{"text": "503 alert", "p": 3}, {"text": "ok check", "p": 1}]
total_chars = sum(len(o["text"]) for o in obs)
has_crit = any(o["p"] == 3 for o in obs)
all_filled = all(o["text"] != "" for o in obs)
print(total_chars, has_crit, all_filled)
```
Output:
```text
17 True True
```

### 1.4 Readability rule: don't over-nest!
Comprehensions are amazing for **one** filter + **one** transform. The moment you track running totals (like a token budget cap!), switch back to a clear `for` loop — your future self (and teammates) will thank you!

---

## Part 2: Agentic AI Connection

Context windows cost money and have hard limits. Comprehensions and generator expressions make **memory preparation** crisp and expressive:
- **Clean tags & filter noise:** `[o for o in observations if o["priority"] >= 2]` drops low-priority chatter before calling the LLM.
- **Measure token budgets cleanly:** `total_tokens = sum(len(m["text"]) // 4 for m in messages)` computes the exact footprint without building an extra list.
- **Safety flags in one line:** `any(o["priority"] == 3 for o in kept)` instantly alerts the agent loop that a P3 outage exists in context.
- **Unique affected services:** `{o["service"] for o in kept}` deduplicates repeated alerts before sending a summary.

---

## Part 3: Line-by-Line Walkthrough of `example_31.py`

1. **`raw_tags` -> `clean_tags`:** Strips whitespace, drops empty entries via `if tag.strip() != ""`, and lowercases the survivors into `['503', 'checkout', 'urgent']`.
2. **`observations` -> `kept`:** Drops `O2` (`priority: 1`) so only `O1`, `O3`, and `O4` remain in memory.
3. **`token_map`:** Dict comprehension maps each kept ID (`O1`, `O3`, `O4`) to its rough token count (`len(text) // 4`).
4. **`impacted_services`:** Set comprehension deduplicates `"checkout"` (which appears in both `O1` and `O4`), leaving `['billing', 'checkout']` after `sorted()`.
5. **`total_tokens`, `has_critical`, `all_non_empty`:** Three inline generator expressions inside `sum()`, `any()`, and `all()`.
6. **Budget pruning loop (`budget = 14`):** Intentionally written as a readable `for` loop over `sorted(kept, key=lambda ..., reverse=True)`. It selects `O1` (6 tokens) and `O3` (6 tokens) for `used_tokens = 12`, then skips `O4` because `12 + 6 = 18 > 14`.

### Memory Pruning Trace (`budget = 14`)

| Observation | Priority | Est. Tokens | Running Total | Action |
| :--- | :---: | :---: | :---: | :--- |
| `O1` | 3 | 6 | 6 / 14 | **Keep** |
| `O3` | 2 | 6 | 12 / 14 | **Keep** |
| `O4` | 2 | 6 | 18 / 14 *(over!)* | **Skip** |

### Exact Output of `example_31.py`

```text
=== Clean Tags (List Comprehension) ===
['503', 'checkout', 'urgent']

=== Kept High-Priority Observations ===
O1 (P3, checkout): HTTP 503 outage in region A
O3 (P2, billing): Invoice webhook delayed 40s
O4 (P2, checkout): Retry queue growing fast

=== Token Map (Dict Comprehension) ===
{'O1': 6, 'O3': 6, 'O4': 6}

=== Impacted Services (Set Comprehension) ===
['billing', 'checkout']

=== Token Budget Summary (Generator Expressions) ===
total_tokens=18 | has_critical=True | all_non_empty=True

Pruned to budget=14: selected=['O1', 'O3'], used_tokens=12
```

---

## Part 4: Common Errors & Fixes

### 1. Expecting the comprehension loop variable to exist outside
```python
xs = [n * 2 for n in [1, 2, 3]]
print(n)
```
Error (Python 3.12):
```text
NameError: name 'n' is not defined
```
**Fix:** Loop variable `n` is local to the comprehension — inspect `xs`, not `n`.

### 2. Putting `else` at the end instead of before `for`
```python
[x for x in [1, 2] if x > 1 else 0]
```
Error (Python 3.12):
```text
SyntaxError: invalid syntax (<L31_if_else_wrong_pos>, line 1)
```
**Fix:** Filter-only `if` goes at the end (`[x for x in nums if x > 1]`); `a if cond else b` goes at the **front**: `[x if x > 1 else 0 for x in nums]`.

### 3. Putting unhashable lists inside a set comprehension
```python
[{x} for x in [[1], [2]]]
```
Error (Python 3.12):
```text
TypeError: unhashable type: 'list'
```
**Fix:** Sets require hashable elements (strings, ints, tuples) — use a tuple or string field like `{item["service"] for item in kept}`.

### 4. Using `sum()` on strings instead of numbers
```python
sum('hi' for _ in [1, 2])
```
Error (Python 3.12):
```text
TypeError: unsupported operand type(s) for +: 'int' and 'str'
```
**Fix:** `sum()` is for numbers (`sum(len(s) for s in ...)`); use `"".join(...)` for strings!

---

## Part 5: Quick Check Quiz

1. In `[expr for x in items if cond]`, which runs first for each item: `if cond` or `expr`?
2. What is the syntax difference between a **dict** comprehension and a **set** comprehension?
3. Why is `sum(len(m["text"]) for m in msgs)` slightly more efficient than `sum([len(m["text"]) for m in msgs])`?
4. When should you use a regular `for` loop instead of a comprehension?
5. What does `any(o["priority"] == 3 for o in [])` return on an empty list?

<details>
<summary><b>Click to reveal answers</b></summary>

1. `if cond` runs first — `expr` is only evaluated for items that pass the filter.
2. Dict comprehensions have a colon (`{k: v for ...}`); set comprehensions have only one expression (`{v for ...}`).
3. The generator expression streams values one by one into `sum()` without allocating a temporary list in memory.
4. When the step needs running accumulators, multiple conditions, side effects, or nested loops that hurt readability.
5. `False` (no item satisfied the condition).

</details>

### Mini Extension Challenge
Add a comprehension to `example_31.py` that builds a list of formatted one-line summaries `["O1:checkout", "O3:billing", "O4:checkout"]` from `kept`.

---

## Run Commands

```bash
python3 module_06_functions_and_tools/lessons/lesson_31_comprehensions_and_transforms/example_31.py
python3 module_06_functions_and_tools/lessons/lesson_31_comprehensions_and_transforms/exercise_31.py
python3 module_06_functions_and_tools/lessons/lesson_31_comprehensions_and_transforms/solution_31.py
```
