# Lesson 26: Nested Collections

**Lesson Goal:** Combine lists and dictionaries to model rich multi-turn agent memory, navigate deep keys safely with `.get()` chaining, group records into dicts of lists, and filter/sort manually (no `lambda` needed yet!).  
**Estimated Time:** 25–30 minutes  
**Prerequisites:** Modules 01–04 + Lessons 21–25 (lists, slicing, copying, tuples, `enumerate()`, dicts, sets, nested `for` loops)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **List of dicts** | A sequence where each item is a structured record dictionary. | A deck of index cards, each with labeled fields. | `[{"role": "user", "content": "Hi"}]` |
| **Dict of lists** | A dictionary mapping each category key to a list of items. | Labeled inbox trays, each holding a stack of memos. | `{"user": ["Hi", "Help"]}` |
| **Deep access** | Chaining `[...]` lookups step by step through nested layers. | Opening a binder -> tab -> pocket -> note. | `msgs[0]["meta"]["source"]` |
| **Safe `.get()` chaining** | Using `d.get("meta") or {}` before reading inner keys so `None` never crashes. | Checking a pocket exists before reaching inside it. | `(msg.get("meta") or {}).get("source", "?")` |
| **Manual filter** | Building a new list with a `for` loop and an `if` condition. | Hand-picking urgent tickets off a stack. | `if msg["priority"] >= 2: out.append(msg)` |
| **Manual sort** | Reordering a copied list using nested `for` loops and a `temp` swap. | Sorting cards by priority number two at a time. | `if ranked[j]["priority"] > ranked[i]["priority"]:` |
| **Metadata** *(AI)* | Extra context attached to a message (`source`, `tags`, `priority`). | A sticky label showing where an email came from. | `"meta": {"tags": ["incident"]}` |

---

## Part 1: Core Python — Step by Step

### 1.1 List of dictionaries
```python
turns = [
    {"role": "system", "content": "Be brief"},
    {"role": "user", "content": "503 error"},
]
print(turns[1]["role"], "->", turns[1]["content"])
```
Output:
```text
user -> 503 error
```
Read chained brackets left to right: `turns[1]` is a `dict`, so `["content"]` reads inside that dict.

### 1.2 Safe deep `.get()` chaining (handling missing or `None` sub-dicts)
```python
msg = {"role": "assistant", "meta": None}
meta = msg.get("meta") or {}
print(meta.get("source", "internal"))
```
Output:
```text
internal
```
Notice why `or {}` matters: if `"meta"` exists with value `None`, `msg.get("meta", {})` still returns `None`, and calling `.get()` on `None` crashes! Using `msg.get("meta") or {}` handles *both* missing keys and `None`.

### 1.3 Dict of lists (grouping records by key)
```python
turns = [{"role": "user", "text": "Hi"}, {"role": "user", "text": "503"}]
by_role = {}
for t in turns:
    r = t["role"]
    if r not in by_role:
        by_role[r] = []
    by_role[r].append(t["text"])
print(by_role)
```
Output:
```text
{'user': ['Hi', '503']}
```

### 1.4 Manual filtering & manual sorting (zero `lambda`!)
```python
items = [{"p": 1, "name": "hi"}, {"p": 3, "name": "503"}]
ranked = items.copy()
for i in range(len(ranked)):
    for j in range(i + 1, len(ranked)):
        if ranked[j]["p"] > ranked[i]["p"]:
            temp = ranked[i]
            ranked[i] = ranked[j]
            ranked[j] = temp
print(ranked[0]["name"], ranked[1]["name"])
```
Output:
```text
503 hi
```
*(In Lesson 30 you will learn `lambda`, which lets Python's `sorted()` do this in one line — understanding the manual loop first makes `lambda` effortless!)*

---

## Part 2: Agentic AI Connection

Real agent frameworks store conversation memory as a **list of dicts** where every turn has `role`, `content`, `priority`, and optional `meta` (such as `source` and `tags`):

- **Safe `.get()` chaining** prevents crashes when system-generated turns omit `meta`.
- **Dicts of lists** let telemetry dashboards group messages by role or tag.
- **Manual filtering & sorting** let you surface high-priority alerts (`priority >= 2`) before calling the LLM — without forward-referencing `lambda` or comprehensions.

```python
memory = [
    {"role": "user", "content": "Hello", "priority": 1},
    {"role": "user", "content": "DB 503!", "priority": 3},
]
urgent = []
for msg in memory:
    if msg.get("priority", 0) >= 3:
        urgent.append(msg["content"])
print("Urgent turns:", urgent)
```
Output:
```text
Urgent turns: ['DB 503!']
```

---

## Part 3: Line-by-Line Walkthrough of `example_26.py`

1. **Nested memory list (Lines 6–28):** Holds 4 message dicts. The first three include `"meta": {"source": ..., "tags": [...]}`; the fourth (`assistant`) intentionally omits `"meta"`.
2. **Safe deep traversal (Lines 31–37):** Uses `enumerate(memory, start=1)` and `meta = msg.get("meta") or {}`. Safely extracts `source` (default `"internal"`) and `tags` (default `[]`), printing `tags=[none]` when empty.
3. **Grouping into a dict of lists (Lines 40–49):** Loops through `memory`, creates an empty list the first time each `role` appears, appends `msg["content"]`, and displays each role group joined by `" | "`.
4. **Manual filter (Lines 52–55):** Copies only messages with `priority >= 2` into `important` (dropping the `"invoice total?"` turn with `priority = 1`).
5. **Manual sort high -> low (Lines 58–68):** Copies `important` into `ranked`, swaps elements with nested `for` loops whenever `ranked[j]["priority"] > ranked[i]["priority"]`, and prints the priority-ordered turns.

### Nested Structure Map (`memory[2]`)

| Access Expression | Result Type | Value |
| :--- | :---: | :--- |
| `memory` | `list` | 4 message dictionaries |
| `memory[2]` | `dict` | The `"503 outage!"` user turn |
| `memory[2]["meta"]` | `dict` | `{"source": "alert", "tags": ["incident", "503"]}` |
| `memory[2]["meta"]["tags"]` | `list` | `["incident", "503"]` |
| `memory[2]["meta"]["tags"][1]` | `str` | `"503"` |

### Exact Output of `example_26.py`

```text
=== Multi-Turn Agent Memory ===
Memory turns:
  1. [system] p=3 src=policy tags=[pinned, safety] -> Respond concisely with verified facts.
  2. [user] p=1 src=chat tags=[billing] -> What is my invoice total?
  3. [user] p=3 src=alert tags=[incident, 503] -> Checkout returns 503 outage!
  4. [assistant] p=2 src=internal tags=[none] -> Checking api-gateway health now.

Grouped by role:
  system (1): Respond concisely with verified facts.
  user (2): What is my invoice total? | Checkout returns 503 outage!
  assistant (1): Checking api-gateway health now.

Important turns sorted by priority (high -> low):
  p=3 [system] Respond concisely with verified facts.
  p=3 [user] Checkout returns 503 outage!
  p=2 [assistant] Checking api-gateway health now.
```

---

## Part 4: Common Errors & Fixes

### 1. Chaining `.get()` when the parent value is `None` -> `AttributeError`
```python
msg = {'role': 'user', 'meta': None}
print(msg.get('meta').get('tier'))
```
Verbatim Python 3.12 error: `AttributeError: 'NoneType' object has no attribute 'get'`  
**Fix:** Use `(msg.get('meta') or {}).get('tier', 'unknown')`.

### 2. Deep direct indexing on a missing nested key -> `KeyError`
```python
msg = {'role': 'user', 'meta': {'tier': 'pro'}}
print(msg['meta']['region'])
```
Verbatim Python 3.12 error: `KeyError: 'region'`  
**Fix:** Use `.get('region', 'unknown')` on the inner dictionary too.

### 3. Indexing a list of dicts with a string key -> `TypeError`
```python
msgs = [{'role': 'user'}]
print(msgs['role'])
```
Verbatim Python 3.12 error: `TypeError: list indices must be integers or slices, not str`  
**Fix:** Index the list with an integer first (`msgs[0]['role']`), or loop over `msgs`.

### 4. Calling `.sort()` directly on a list of dicts -> `TypeError`
```python
items = [{'p': 2}, {'p': 1}]
items.sort()
```
Verbatim Python 3.12 error: `TypeError: '<' not supported between instances of 'dict' and 'dict'`  
**Fix:** Python doesn't know which key to compare. Use the manual nested-loop swap shown in this lesson (and later, `sorted(..., key=lambda ...)` in Lesson 30).

### 5. Calling `.append()` on a dict value that is a `str` instead of a `list` -> `AttributeError`
```python
data = {'tags': 'urgent'}
data['tags'].append('vip')
```
Verbatim Python 3.12 error: `AttributeError: 'str' object has no attribute 'append'`  
**Fix:** Initialize multi-value fields as lists (`data = {'tags': ['urgent']}`).

---

## Part 5: Quick Check Quiz

1. Why is `msg.get("meta") or {}` safer than `msg.get("meta", {})`?
2. What data structure is best for grouping message contents by `"role"`?
3. Why does `memory.sort()` crash when `memory` is a list of dicts?
4. What happens if you try `msgs["role"]` when `msgs` is a list of dicts?
5. Why should you call `ranked = important.copy()` before manually sorting?

<details>
<summary><b>Click to reveal answers</b></summary>

1. If `"meta"` is present with value `None`, `msg.get("meta", {})` returns `None`, causing `AttributeError` on the next `.get()`. Using `or {}` converts `None` into an empty dict.
2. A **dict of lists** mapping each role string to a list of content strings (e.g., `{"user": [...]}`).
3. Dictionaries cannot be compared with `<`, so Python raises `TypeError: '<' not supported between instances of 'dict' and 'dict'`.
4. `TypeError: list indices must be integers or slices, not str` — you must index `msgs[0]` or loop first.
5. Copying prevents reordering the caller's original `important` list in place.

</details>

### Mini Extension Challenge
Add a `"by_tag"` dict of lists in `example_26.py` that maps every tag (like `"503"`, `"pinned"`, `"billing"`) to a list of message contents carrying that tag. Use `meta = msg.get("meta") or {}` and a nested `for tag in meta.get("tags", []):` loop!

---

## Run Commands

```bash
python3 module_05_collections_and_memory/lessons/lesson_26_nested_collections/example_26.py
python3 module_05_collections_and_memory/lessons/lesson_26_nested_collections/exercise_26.py
python3 module_05_collections_and_memory/lessons/lesson_26_nested_collections/solution_26.py
```
