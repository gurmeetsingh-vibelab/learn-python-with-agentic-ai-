# Lesson 06: Comprehensions, JSON & Context-Window Budgeting

---

## Part 1: Core Python — Comprehensions, `json`, and `sorted(..., key=lambda ...)`

### 1.1 List, Dict & Set Comprehensions
A **comprehension** builds a new collection by transforming and/or filtering items from an existing iterable in one clear expression:

```python
numbers = [1, 2, 3, 4, 5]

# List comprehension: [transform for item in source if condition]
evens_squared = [n * n for n in numbers if n % 2 == 0]   # [4, 16]

# Dict comprehension: {key_expr: val_expr for item in source}
lengths = {w: len(w) for w in ["agent", "tool"]}         # {'agent': 5, 'tool': 4}

# Set comprehension: {expr for item in source}
roles = {m["role"] for m in [{"role": "user"}, {"role": "user"}, {"role": "tool"}]}
# {'user', 'tool'}
```
**Rule of thumb:** Comprehensions shine for 1 loop + 1 simple filter. If you need `try/except` or complex multi-branch logic, write a standard `for` loop for readability.

### 1.2 Working with `json` (`loads` vs `dumps`)
**JSON** is the standard text format for APIs, configs, and LLM tool calls. Watch the two subtle differences from Python dicts:
- JSON strings **always** use double quotes (`"key"`), never single quotes (`'key'`).
- JSON uses `true` / `false` / `null` (lowercase), whereas Python uses `True` / `False` / `None`.

Python's `json` module converts back and forth automatically:
```python
import json

# JSON string -> Python dict/list ("load string")
raw = '{"tool": "search", "limit": 3, "strict": true}'
obj = json.loads(raw)     # {'tool': 'search', 'limit': 3, 'strict': True}

# Python dict/list -> JSON string ("dump string")
pretty = json.dumps(obj, indent=2, sort_keys=True)
```
Using `sort_keys=True` makes JSON strings **canonical** (deterministic key order), which is handy when comparing or deduplicating payloads!

### 1.3 Sorting with `sorted(..., key=lambda ...)`
- `items.sort()` modifies `items` in place and returns `None`.
- `sorted(items, ...)` returns a **new** sorted list, leaving `items` untouched.
- A **`lambda`** is a tiny one-line function (`lambda item: item["score"]`) used to tell `sorted()` which field to sort by:
```python
docs = [{"id": "a", "score": 0.4}, {"id": "b", "score": 0.9}]
best_first = sorted(docs, key=lambda d: d["score"], reverse=True)
# [{'id': 'b', 'score': 0.9}, {'id': 'a', 'score': 0.4}]
```

---

## Part 2: Why This Matters in Agentic AI

1. **Parsing Structured LLM Outputs:**
   - LLMs return JSON strings (`'{"tool": "query_metrics", "args": {"service": "api"}}'`).
   - Wrapping `json.loads()` in `try / except json.JSONDecodeError` prevents malformed model responses from crashing your runtime.
2. **Extracting Context Signals (`comprehensions`):**
   - Pull just user questions (`[m["content"] for m in msgs if m["role"] == "user"]`), tool names, or document IDs cleanly.
3. **Greedy Token-Budget Packing (`sorted` + `lambda`):**
   - Suppose retrieval returns 10 memories totaling 2,000 tokens, but your prompt only has 400 tokens left.
   - Sort memories by relevance `score` descending (`reverse=True`), loop through, and pack items until adding the next item would exceed `max_tokens`!

---

## Part 3: Walkthrough of `example_06.py`

In [example_06.py](example_06.py):
1. **Part A (`Simple Comprehension & JSON Basics`):**
   - Doubles numbers `> 2` with `[n * 2 for n in nums if n > 2]`.
   - Parses `simple_json` into a Python `dict` using `json.loads()`.
2. **Part B (`JSON Tool Calls & Token Budget Packing`):**
   - Parses `raw_model_response` to read `"tool"` and `"args"`.
   - `select_memories_within_budget(memories, max_tokens=26)`:
     - Sorts `candidate_memories` (`m2` score `0.95`, `m3` score `0.81`, `m1` score `0.42`).
     - `m2` (~13 tokens) fits (`13 <= 26`), `m3` (~11 tokens) fits (`13 + 11 = 24 <= 26`), `m1` (~7 tokens) would reach `31 > 26` so it is skipped!
   - Extracts `["m2", "m3"]` with a list comprehension and prints pretty JSON via `json.dumps(packed, indent=2)`.

---

## Part 4: Guide for `exercise_06.py`

In [exercise_06.py](exercise_06.py), complete two functions:

1. **`extract_tool_names(raw_json_calls)`**
   - Iterate over `raw_json_calls`.
   - Wrap `data = json.loads(raw)` in `try / except json.JSONDecodeError: continue` so invalid JSON strings like `"not-valid-json"` are skipped cleanly.
   - Check `if isinstance(data, dict) and "tool" in data:` before appending `str(data["tool"])`.

2. **`summarize_user_turns(messages)`**
   - Return `[m["content"].strip() for m in messages if m.get("role") == "user"]`.

Run both files:
```bash
python module_02_data_structures_and_tool_memory/lessons/lesson_06_comprehensions_json_and_context_windows/example_06.py
python module_02_data_structures_and_tool_memory/lessons/lesson_06_comprehensions_json_and_context_windows/exercise_06.py
```

---

## Common Pitfalls

1. **Passing single-quoted Python string to `json.loads()`:** `json.loads("{'a': 1}")` raises `JSONDecodeError`. JSON requires double quotes.
2. **Assigning `x = items.sort()`:** `.sort()` returns `None`! Use `sorted(...)` when you want a new sorted list.
3. **Assuming `json.loads()` always returns a `dict`:** `json.loads('"hello"')` returns a `str`, and `json.loads('[1, 2]')` returns a `list`. Always verify `isinstance(data, dict)`.

### Quick Check Questions
1. What is the difference between `json.loads()` and `json.dumps()`? *(Answer: `loads` parses a JSON string into Python objects; `dumps` serializes Python objects into a JSON string.)*
2. Why does `json.dumps(obj, sort_keys=True)` help when deduplicating tool calls? *(Answer: `{"a": 1, "b": 2}` and `{"b": 2, "a": 1}` serialize to the exact same string.)*
3. Why does `sorted(memories, key=lambda m: m["score"], reverse=True)` include `reverse=True`? *(Answer: Highest-scoring memories come first so they get priority in the token budget.)*
