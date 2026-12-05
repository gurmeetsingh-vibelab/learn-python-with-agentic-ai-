# Lesson 06: Comprehensions, JSON & Context-Window Budgeting

---

## Glossary: Key Terms Used in This Lesson (With Explanations & Examples)

| Term | Plain-English Explanation | Concrete Example |
| :--- | :--- | :--- |
| **List Comprehension** | A compact 1-line syntax for creating a new `list` by filtering and transforming items from another collection. | `[n * 2 for n in [1, 2, 3] if n > 1]` -> `[4, 6]` |
| **Inline Conditional (`A if cond else B`)** | A 1-line expression choosing value `A` when `cond` is True, otherwise `B`. | `"ok" if score >= 50 else "fail"` |
| **`import json`** | Loads Python's built-in standard-library module for reading and writing JSON text (no `pip install` needed). | `import json` |
| **JSON** | Universal text format for APIs & LLM tool calls. Always uses double quotes `"` and lowercase `true`/`false`/`null`. | `'{"tool": "search", "strict": true}'` |
| **`json.loads(text)`** | **"Load string"** — converts a JSON `str` into Python objects (`dict`, `list`, `int`, etc.). | `json.loads('{"a": 1}')` -> `{'a': 1}` |
| **`json.dumps(obj)`** | **"Dump string"** — converts a Python `dict`/`list` back into a JSON `str` (supports `indent=2`, `sort_keys=True`). | `json.dumps({"a": 1})` -> `'{"a": 1}'` |
| **`json.JSONDecodeError`** | The specific exception raised when `json.loads()` receives broken/invalid JSON text. | `json.loads("{bad")` -> `JSONDecodeError` |
| **`try / except`** | Python's safety net: try running risky code inside `try:`, and handle any failure cleanly inside `except:` instead of crashing. | `try: x = json.loads(s) except json.JSONDecodeError: ...` |
| **`continue`** | Loop keyword that immediately skips the rest of the current iteration and jumps to the next item. | `except json.JSONDecodeError: continue` |
| **`isinstance(val, dict)`** | Runtime check returning `True` if `val` is a `dict` (important because `json.loads("123")` returns an `int`, not a `dict`!). | `isinstance({"a": 1}, dict)` -> `True` |
| **`sorted(items, key=..., reverse=True)`** | Returns a **new** sorted list without changing `items`. `reverse=True` sorts largest-to-smallest. | `sorted([3, 1, 2], reverse=True)` -> `[3, 2, 1]` |
| **`lambda`** | A tiny 1-line anonymous function without `def`, commonly passed to `sorted(..., key=...)`. | `lambda m: m["score"]` |
| **`dict[str, object]`** | Type hint meaning a dictionary whose keys are strings and whose values can be mixed types (`str`, `float`, `bool`, etc.). | `{"id": "m1", "score": 0.95}` |
| **`# type: ignore[arg-type]`** | A comment (ignored by Python at runtime) telling strict static type checkers like `mypy` to allow a deliberate type cast. | `float(m["score"])  # type: ignore[arg-type]` |
| **Context-Window Budgeting** | Selecting the highest-value memories/messages that fit under an LLM's `max_tokens` ceiling. | Pack `m2` (12 tok) + `m3` (11 tok) <= 26 max |

---

## Part 1: Core Python — Comprehensions, JSON, Sorting & `try / except`

### 1.1 List Comprehensions (Step-by-Step Comparison with `for` Loops)
Suppose you want a list of doubled numbers for every number `> 2` in `nums = [1, 2, 3, 4]`.

**The traditional `for` loop (4 lines):**
```python
doubled_large = []
for n in nums:
    if n > 2:
        doubled_large.append(n * 2)
# doubled_large -> [6, 8]
```

**The list comprehension (1 line):**
```python
doubled_large = [n * 2 for n in nums if n > 2]
```
Read it in **execution order**:
1. `for n in nums` -> visits each item (`1, 2, 3, 4`)
2. `if n > 2` -> keeps only items passing the filter (`3, 4`)
3. `n * 2` -> transforms each kept item (`6, 8`) and collects them into a new `list`!

You can also skip the `if` filter when you want to transform every item:
```python
packed_ids = [m["id"] for m in packed]   # Extracts every "id" field into a list
```
*(Bonus: Python also supports `{k: v for ...}` dict comprehensions and `{x for ...}` set comprehensions!)*

### 1.2 Inline Conditional (`value_if_true if condition else value_if_false`)
In `example_06.py`, you will see:
```python
return max(1, len(text) // 4) if text.strip() else 0
```
That 1-line expression works identically to this 4-line `if / else`:
```python
if text.strip():
    return max(1, len(text) // 4)
else:
    return 0
```
It reads just like English: *"Return `max(1, len(text) // 4)` **if** `text.strip()` is non-empty, **else** `0`."*

### 1.3 Working with `json` (`json.loads` and `json.dumps`)
`json` comes built right into Python (`import json`). Notice how JSON syntax differs slightly from Python dictionary literals:
- JSON **always** requires double quotes `"` around keys and strings (`'{"user": "Asha"}'`).
- JSON writes lowercase `true`, `false`, `null`; Python converts them automatically to `True`, `False`, `None`.

**Converting JSON string -> Python (`json.loads` = "load string"):**
```python
import json

raw = '{"tool": "search_docs", "args": {"query": "429", "limit": 3}}'
tool_call = json.loads(raw)
print(tool_call["tool"])            # "search_docs"
print(tool_call["args"]["limit"])   # 3  (nested dict lookup!)
```

**Converting Python -> JSON string (`json.dumps` = "dump string"):**
```python
pretty = json.dumps(tool_call, indent=2)            # Multi-line indented formatting
canonical = json.dumps(tool_call, sort_keys=True)   # Keys sorted A-Z for reliable comparison
```

### 1.4 Guarding Broken JSON with `try / except json.JSONDecodeError` + `isinstance`
*(We cover exceptions in full detail in Lesson 08—here is the simple pattern used in `exercise_06.py`!)*
If an LLM outputs broken text like `"not-valid-json"`, `json.loads(...)` crashes with `json.JSONDecodeError`. Wrapping it in `try / except` lets your loop skip bad items safely using `continue`:
```python
for raw in raw_json_calls:
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        continue   # Skip broken JSON and jump to the next string!

    # Always check `isinstance(data, dict)` because json.loads("123") gives an int, not a dict!
    if isinstance(data, dict) and "tool" in data:
        names.append(str(data["tool"]))
```

### 1.5 Sorting Dicts with `sorted(..., key=lambda ..., reverse=True)`
Python knows how to sort `[3, 1, 2]`, **but** if you try `sorted([{"score": 0.4}, {"score": 0.9}])`, Python doesn't know *which* field inside each dict to compare (`TypeError: '<' not supported between instances of 'dict' and 'dict'`).

You teach `sorted()` how to compare two dicts using **`key=lambda ...`**:
- A `lambda` is a miniature 1-line function: `lambda m: float(m["score"])` means *"Given one memory dict `m`, return its numeric `score`."*
- `reverse=True` sorts **highest first** (`0.95 -> 0.81 -> 0.42`).
- Unlike `.sort()` (which mutates the list in place and returns `None`), `sorted(...)` returns a **brand-new sorted list**!

### 1.6 Decoding `dict[str, object]` & `# type: ignore[arg-type]`
In `example_06.py`:
- `memories: list[dict[str, object]]`: Because each memory dict mixes `"id"` (`str`), `"score"` (`float`), and `"text"` (`str`), `object` is Python's base type covering *any* value type.
- `float(m["score"])` and `str(item["text"])` convert those values explicitly before math/text operations.
- `# type: ignore[arg-type]` is a normal Python comment (ignored at runtime) telling strict static type checkers (`mypy`) not to complain about passing `object` into `float(...)`.

---

## Part 2: Agentic AI Concepts Explained Simply (With Examples & Output)

### 2.1 Why Agents Speak JSON & Budget Their Context Window
When an LLM wants to run a tool, plain English like *"Hey maybe check docs for 429"* is hard for Python to parse reliably. So modern LLMs emit structured JSON payloads (`{"tool": "search_docs", "args": {...}}`). Your Python runtime parses that JSON with `json.loads()`, checks `isinstance(data, dict)`, validates keys (`"tool"`), and catches `JSONDecodeError` so a single formatting slip never crashes the whole agent.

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
4. **Cramming `try/except` inside a list comprehension:** Comprehensions cannot contain `try/except` blocks—use a clear `for` loop when parsing untrusted JSON!

### Quick Check Questions
1. What is the difference between `json.loads()` and `json.dumps()`? *(Answer: `loads` parses a JSON string into Python objects; `dumps` converts Python objects into a JSON string.)*
2. What does `max(1, len(text) // 4) if text.strip() else 0` return when `text = "   "`? *(Answer: `0`, because `text.strip()` is empty/falsy.)*
3. Why does `example_06.py` use `sorted(memories, key=lambda m: float(m["score"]), reverse=True)`? *(Answer: Sorts a new list of memory dicts by numeric score from highest to lowest.)*
4. Why does `extract_tool_names` use a `for` loop instead of a single list comprehension? *(Answer: Because `json.loads` needs a `try / except json.JSONDecodeError` block to skip broken JSON safely.)*
5. Why should you check `isinstance(data, dict)` after `json.loads()`? *(Answer: Valid JSON like `"123"` or `"[1, 2]"` parses into an `int` or `list`, not a `dict`.)*
