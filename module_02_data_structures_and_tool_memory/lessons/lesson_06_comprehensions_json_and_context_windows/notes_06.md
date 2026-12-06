# Lesson 06: Comprehensions, JSON & Context-Window Budgeting

---

## Glossary: Key Terms Used in This Lesson (With Explanations & Examples)

| Term | Plain-English Explanation | Concrete Example |
| :--- | :--- | :--- |
| **List Comprehension** | Compact 1-line syntax that builds a brand-new `list` by transforming and/or filtering items from another collection. | `[n * 2 for n in [1, 2, 3] if n > 1]` -> `[4, 6]` |
| **Dict Comprehension** | Compact 1-line syntax inside `{k: v ...}` that builds a new `dict` from another collection or dictionary. | `{m["id"]: m["score"] for m in mems}` |
| **Set Comprehension** | Compact 1-line syntax inside `{expr for ...}` that builds a new `set` (automatically removing duplicates). | `{m["role"] for m in msgs}` -> `{'system', 'user'}` |
| **Generator Expression** | Parenthesized `(expr for x in items)` that computes values **one at a time** (lazily) without allocating an intermediate list—ideal inside `sum(...)` or `any(...)`. | `sum(len(t) for t in texts)` |
| **Inline Conditional (`A if cond else B`)** | A 1-line ternary expression returning `A` when `cond` is `True`, otherwise `B`. | `"ok" if score >= 50 else "fail"` |
| **`import json`** | Loads Python's built-in standard-library module for reading and writing JSON text (no `pip install` needed). | `import json` |
| **JSON (Serialization / Deserialization)** | Universal text format for APIs & LLM tool calls. **Serializing** converts Python -> JSON string (`dumps`); **deserializing** converts JSON string -> Python (`loads`). | `'{"tool": "search", "strict": true}'` |
| **`json.loads(text)`** | **"Load string"** — parses a JSON `str` into Python objects (`dict`, `list`, `str`, `int`, `float`, `bool`, `None`). | `json.loads('{"a": 1}')` -> `{'a': 1}` |
| **`json.dumps(obj)`** | **"Dump string"** — converts a Python `dict`/`list` back into a JSON `str` (supports `indent=2`, `sort_keys=True`). | `json.dumps({"a": 1})` -> `'{"a": 1}'` |
| **`json.JSONDecodeError`** | The specific exception raised when `json.loads()` receives broken/invalid JSON text (e.g., single quotes or missing braces). | `json.loads("{bad")` -> `JSONDecodeError` |
| **`try / except`** | Python's error-handling safety net: run risky code in `try:`, and handle expected failures cleanly in `except:` instead of crashing. | `try: x = json.loads(s) except json.JSONDecodeError: ...` |
| **`continue`** | Loop control keyword that immediately skips the rest of the current iteration and jumps to the next item. | `except json.JSONDecodeError: continue` |
| **`isinstance(val, dict)`** | Runtime type check returning `True` if `val` is a `dict` (essential because `json.loads("123")` returns an `int`, not a `dict`!). | `isinstance({"a": 1}, dict)` -> `True` |
| **`sorted(items, key=..., reverse=True)`** | Built-in function returning a **new** sorted `list` without mutating `items`. `reverse=True` sorts largest-to-smallest. | `sorted([3, 1, 2], reverse=True)` -> `[3, 2, 1]` |
| **`lambda`** | A tiny 1-line anonymous function (`lambda param: expression`) without `def`, commonly passed to `sorted(..., key=...)`. | `lambda m: float(m["score"])` |
| **`dict[str, object]`** | Type hint meaning a dictionary whose keys are strings and whose values can be mixed types (`str`, `float`, `bool`, etc.). | `{"id": "m1", "score": 0.95}` |
| **`# type: ignore[arg-type]`** | A comment (ignored by Python at runtime) telling strict static type checkers like `mypy` to allow a deliberate type cast. | `float(m["score"])  # type: ignore[arg-type]` |
| **Context-Window Budgeting** | Selecting the highest-value memories/messages that fit under an LLM's `max_tokens` ceiling. | Pack `m2` (12 tok) + `m3` (11 tok) <= 26 max |

---

## Part 1: Core Python — Comprehensions, JSON, `try / except`, Sorting & `lambda`

### 1.1 List Comprehensions: Definition, Anatomy & Variants
A **list comprehension** is a concise, Pythonic way to build a **brand-new `list`** from any iterable (`list`, `tuple`, `set`, `dict.items()`).

**General Syntax:**
```python
[expression for item in iterable if condition]
```
Read it in **execution order** (left-to-right starting at `for`):
1. `for item in iterable` -> pull one item at a time.
2. `if condition` *(optional)* -> keep the item only if `condition` is `True`.
3. `expression` -> transform the kept item and append it to the new list.

**Example 1 — Traditional `for` loop vs. List Comprehension (with filter):**
```python
scores = [0.35, 0.92, 0.78, 0.20]

# Traditional 4-line loop:
relevant_loop = []
for s in scores:
    if s >= 0.5:
        relevant_loop.append(round(s * 100))

# Equivalent 1-line list comprehension:
relevant_comp = [round(s * 100) for s in scores if s >= 0.5]
print("Relevant (%):", relevant_comp)
```
**Output:**
```text
Relevant (%): [92, 78]
```

**Example 2 — Transformation Only vs. Inline `if / else` Inside a Comprehension:**
Notice the **critical syntax rule** for `if`:
- **Filtering** (`if` only, drops non-matching items) goes at the **END**: `[x for x in items if x > 0]`
- **Mapping** (`if ... else ...`, keeps *all* items, transforms differently) goes at the **FRONT**: `["high" if s >= 0.8 else "low" for s in scores]`

```python
scores = [0.35, 0.92, 0.78]

# No filter: transform every item
percents = [round(s * 100) for s in scores]

# If/else at the FRONT: label every score
labels = ["high" if s >= 0.8 else "normal" for s in scores]

print("Percents:", percents)
print("Labels:  ", labels)
```
**Output:**
```text
Percents: [35, 92, 78]
Labels:   ['normal', 'high', 'normal']
```

### 1.2 Dict Comprehensions, Set Comprehensions & Generator Expressions
Python uses the exact same comprehension pattern for dictionaries, sets, and lazy generators:

```python
memories = [
    {"id": "m1", "role": "user", "score": 0.42},
    {"id": "m2", "role": "tool", "score": 0.95},
    {"id": "m3", "role": "tool", "score": 0.81},
]

# 1. Dict comprehension `{key: value for ...}` -> fast ID-to-score lookup table
score_by_id = {m["id"]: m["score"] for m in memories if m["score"] >= 0.5}

# 2. Set comprehension `{expr for ...}` -> unique roles present
unique_roles = {m["role"] for m in memories}

# 3. Generator expression `(expr for ...)` -> lazy stream inside sum() (no temp list created!)
high_score_total = sum(m["score"] for m in memories if m["score"] >= 0.5)

print("score_by_id:", score_by_id)
print("unique_roles:", sorted(unique_roles))
print("high_score_total:", round(high_score_total, 2))
```
**Output:**
```text
score_by_id: {'m2': 0.95, 'm3': 0.81}
unique_roles: ['tool', 'user']
high_score_total: 1.76
```

### 1.3 Inline Conditionals (`value_if_true if condition else value_if_false`)
In `example_06.py`, you will see:
```python
return max(1, len(text) // 4) if text.strip() else 0
```
That 1-line **ternary expression** works identically to:
```python
if text.strip():
    return max(1, len(text) // 4)
else:
    return 0
```
Read it like English: *"Return `max(1, len(text) // 4)` **if** `text.strip()` is non-empty, **else** `0`."*

### 1.4 Working with `json`: Serialization, Type Mapping & Formatting
`json` is built into Python's standard library (`import json`). It converts between **Python data structures** (in memory) and **JSON text** (sent over HTTP APIs or returned by LLMs).

**Python <-> JSON Type Mapping:**

| Python Type | JSON Equivalent | Notes |
| :--- | :--- | :--- |
| `dict` | `object` (`{"k": "v"}`) | JSON keys **must** be double-quoted strings |
| `list`, `tuple` | `array` (`[1, 2]`) | Both become JSON arrays; `loads` returns a `list` |
| `str` | `string` (`"hello"`) | Always double quotes `"` (never single `'`) |
| `int`, `float` | `number` (`42`, `3.14`) | Same numeric representation |
| `True`, `False` | `true`, `false` | Lowercase in JSON, capitalized in Python |
| `None` | `null` | `None` <-> `null` |

**Example 1 — `json.loads()` ("load string": JSON text -> Python) & `json.dumps()` ("dump string": Python -> JSON text):**
```python
import json

raw = '{"tool": "search_docs", "args": {"query": "429", "limit": 3}, "strict": true}'
tool_call = json.loads(raw)          # Deserializes JSON string -> Python dict
print("Tool:", tool_call["tool"])
print("Limit:", tool_call["args"]["limit"])   # Nested dict lookup
print("Strict is Python bool:", tool_call["strict"], type(tool_call["strict"]).__name__)

# Serialize back to formatted JSON text:
pretty = json.dumps(tool_call, indent=2)            # Multi-line indented JSON
canonical = json.dumps(tool_call, sort_keys=True)   # Keys sorted A-Z for reliable hashing/diffs
print("Canonical:", canonical)
```
**Output:**
```text
Tool: search_docs
Limit: 3
Strict is Python bool: True bool
Canonical: {"args": {"limit": 3, "query": "429"}, "strict": true, "tool": "search_docs"}
```

### 1.5 Guarding Broken JSON with `try / except json.JSONDecodeError`, `continue` & `isinstance()`
*(We cover exceptions in full detail in Lesson 08—here is the exact defensive pattern used in Lesson 06!)*
If an LLM outputs malformed text like `"{broken"`, `json.loads(...)` raises **`json.JSONDecodeError`**. Even when JSON *is* valid, `json.loads("123")` returns an `int` (`123`), NOT a `dict`!

Always combine **three guards** when parsing untrusted JSON:
1. **`try / except json.JSONDecodeError:`** catches syntax errors without crashing your loop.
2. **`continue`** skips the bad item and jumps straight to the next iteration.
3. **`isinstance(data, dict)`** verifies the parsed JSON is actually a dictionary before checking `"tool" in data`.

```python
import json

for raw in ['{"tool": "ping"}', "{bad", "123", '{"args": {}}']:
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        continue   # Skip broken JSON and move to the next item!

    if isinstance(data, dict) and "tool" in data:
        print("Valid tool:", data["tool"])
```
**Output:**
```text
Valid tool: ping
```

### 1.6 Sorting Dicts with `sorted(..., key=lambda ..., reverse=True)`
Python knows how to sort `[3, 1, 2]`, **but** `sorted([{"score": 0.4}, {"score": 0.9}])` crashes with `TypeError: '<' not supported between instances of 'dict' and 'dict'` because Python doesn't know which key inside each dict to compare!

**How `lambda` + `key=` solves this:**
- A **`lambda`** is a miniature 1-line anonymous function: `lambda parameters: return_expression`
  ```python
  get_score = lambda m: float(m["score"])   # Same as: def get_score(m): return float(m["score"])
  ```
- Passing `key=lambda m: float(m["score"])` tells `sorted()` to extract each dict's numeric `score` when comparing items.
- **`reverse=True`** sorts **highest first** (`0.95 -> 0.81 -> 0.42`).
- Unlike `items.sort()` (which mutates `items` in place and returns `None`), **`sorted(items, ...)`** returns a **brand-new sorted list**!

```python
memories = [{"id": "m1", "score": 0.42}, {"id": "m2", "score": 0.95}, {"id": "m3", "score": 0.81}]
ranked = sorted(memories, key=lambda m: float(m["score"]), reverse=True)
print([m["id"] for m in ranked])   # ['m2', 'm3', 'm1']
```

### 1.7 Decoding `dict[str, object]` & `# type: ignore[arg-type]`
In `example_06.py`:
- `memories: list[dict[str, object]]`: Because each memory dict mixes `"id"` (`str`), `"score"` (`float`), and `"text"` (`str`), `object` is Python's base type covering *any* value type.
- `float(m["score"])` and `str(item["text"])` convert those values explicitly before math/text operations.
- `# type: ignore[arg-type]` is a normal Python comment (ignored at runtime) telling strict static type checkers (`mypy`) not to complain about passing `object` into `float(...)`.

---

## Part 2: Agentic AI Concepts Explained Simply (With Examples & Output)

### 2.1 Why Agents Speak JSON & Budget Their Context Window
When an LLM wants to run a tool, plain English like *"Hey maybe check docs for 429"* is hard for Python to parse reliably. So modern LLMs emit structured JSON payloads (`{"tool": "search_docs", "args": {...}}`). Your Python runtime parses that JSON with `json.loads()`, checks `isinstance(data, dict)`, validates required keys (`"tool"`), and catches `JSONDecodeError` so a single formatting slip never crashes the whole agent.

Meanwhile, when a knowledge base returns 20 memories but your prompt only has room for **26 tokens**, **Context-Window Budgeting** ranks candidates by relevance score (`sorted(..., reverse=True)`) and greedily packs only what fits under `max_tokens`.

### 2.2 Example 1: Safely Parsing Untrusted LLM JSON Tool Calls
Watch how `try / except json.JSONDecodeError` and `isinstance(data, dict)` filter out malformed or incomplete payloads without crashing:

```python
import json

raw_calls = [
    '{"tool": "lookup_order", "args": {"id": 1}}',
    "not-valid-json",
    '{"args": {"id": 2}}',
    '{"tool": "issue_refund", "args": {"id": 1}}',
]

valid_tools = []
for raw in raw_calls:
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        continue
    if isinstance(data, dict) and "tool" in data:
        valid_tools.append(str(data["tool"]))

print("Valid tools:", valid_tools)
```
**Output:**
```text
Valid tools: ['lookup_order', 'issue_refund']
```

### 2.3 Example 2: Greedy Context-Window Packing by Relevance Score
Watch how sorting memories highest-score-first and checking `used_tokens + cost <= max_tokens` packs the highest-signal facts within budget:

```python
memories = [
    {"id": "m1", "score": 0.42, "text": "Old Slack chatter about lunch."},
    {"id": "m2", "score": 0.95, "text": "Runbook: HTTP 429 means enable exponential backoff."},
    {"id": "m3", "score": 0.81, "text": "Gateway burst cap is 120 requests per minute."},
]

ranked = sorted(memories, key=lambda m: float(m["score"]), reverse=True)
selected_ids = []
used_tokens = 0
max_tokens = 26

for item in ranked:
    cost = max(1, len(str(item["text"])) // 4)
    if used_tokens + cost <= max_tokens:
        selected_ids.append(item["id"])
        used_tokens += cost

print("Packed IDs:", selected_ids)
print("Tokens used:", used_tokens)
```
**Output:**
```text
Packed IDs: ['m2', 'm3']
Tokens used: 23
```

---

## Practice: Run the Example & Exercise

All step-by-step code explanations, syntax notes, and worked examples are documented directly inside the Python files:

```bash
python module_02_data_structures_and_tool_memory/lessons/lesson_06_comprehensions_json_and_context_windows/example_06.py
python module_02_data_structures_and_tool_memory/lessons/lesson_06_comprehensions_json_and_context_windows/exercise_06.py
```

---

## Common Pitfalls

1. **Passing single quotes to `json.loads()`:** `json.loads("{'tool': 'search'}")` raises `JSONDecodeError`. JSON requires double quotes `"`.
2. **Assigning `ranked = items.sort()`:** `.sort()` returns `None`! Use `ranked = sorted(items, ...)` instead.
3. **Assuming `json.loads()` always returns a `dict`:** Always guard with `isinstance(data, dict)` before checking `"tool" in data`.
4. **Placing `if/else` at the end of a comprehension:** `[x for x in nums if x > 0 else 0]` is a `SyntaxError`! Filtering (`if` only) goes at the end; `if/else` goes at the front (`[x if x > 0 else 0 for x in nums]`).
5. **Cramming `try/except` inside a list comprehension:** Comprehensions cannot contain `try/except` blocks—use a clear `for` loop when parsing untrusted JSON!

### Quick Check Questions
1. What is the difference between `json.loads()` and `json.dumps()`? *(Answer: `loads` parses a JSON string into Python objects; `dumps` converts Python objects into a JSON string.)*
2. What does `max(1, len(text) // 4) if text.strip() else 0` return when `text = "   "`? *(Answer: `0`, because `text.strip()` is empty/falsy.)*
3. Why does `example_06.py` use `sorted(memories, key=lambda m: float(m["score"]), reverse=True)`? *(Answer: Sorts a new list of memory dicts by numeric score from highest to lowest.)*
4. How does `{m["id"]: m["score"] for m in memories}` differ from `[m["id"] for m in memories]`? *(Answer: The first is a dict comprehension producing a `{id: score}` dictionary; the second is a list comprehension producing a list of IDs.)*
5. Why should you check `isinstance(data, dict)` after `json.loads()`? *(Answer: Valid JSON like `"123"` or `"[1, 2]"` parses into an `int` or `list`, not a `dict`.)*
