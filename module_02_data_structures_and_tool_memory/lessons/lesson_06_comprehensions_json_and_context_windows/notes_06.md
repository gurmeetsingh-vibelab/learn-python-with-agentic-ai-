# Lesson 06: Comprehensions, JSON & Context-Window Budgeting

---

## Part 1: Core Python — Comprehensions, JSON & Context-Window Budgeting

### List Comprehensions — A Compact Way to Build Lists
Suppose you have a list of numbers and want a new list containing only the doubled values of numbers greater than `2`.

The classic `for`-loop way:
```python
numbers = [1, 2, 3, 4]
doubled = []
for n in numbers:
    if n > 2:
        doubled.append(n * 2)
# doubled -> [6, 8]
```

A **list comprehension** writes the exact same logic in one readable line:
```python
doubled = [n * 2 for n in numbers if n > 2]  # [6, 8]
```
Read it left to right:
`[<expression> for <item> in <collection> if <optional_condition>]`

### JSON (`json` Standard Library)
**JSON (JavaScript Object Notation)** is the universal text format programs and APIs use to exchange structured data. It looks almost identical to Python dicts and lists, except strings always use **double quotes `"`**.

Python's built-in `json` module converts between JSON strings and Python dicts/lists:
- `json.loads(text)` (**load s**tring): JSON text (`str`) -> Python `dict` or `list`.
- `json.dumps(obj, indent=2)` (**dump s**tring): Python `dict` or `list` -> formatted JSON `str`.

```python
import json

text = '{"name": "Asha", "level": 2}'
data = json.loads(text)        # {"name": "Asha", "level": 2}
print(data["name"])            # Asha
```
If `text` is broken JSON (like `"{oops"`), `json.loads(text)` raises `json.JSONDecodeError`, which you can handle cleanly with `try / except`.

### Sorting with `lambda` (Short Inline Key Functions)
To sort a list of dictionaries by a specific field (like `"score"`):
```python
items = [{"name": "low", "score": 10}, {"name": "high", "score": 95}]
top_first = sorted(items, key=lambda item: item["score"], reverse=True)
```
Here `lambda item: item["score"]` is a quick one-line function telling `sorted()` which number to sort by.

---

## Part 2: Why This Matters in Agentic AI

Modern LLMs output tool calls and structured responses in **JSON** (`{"tool": "search_docs", "args": {"query": "rate limit 429"}}`). Meanwhile, an agent's memory often holds more retrieved documents or chat turns than fit inside its token budget:
- **List comprehensions** extract message contents (`[m["content"] for m in messages if m["role"] != "tool"]`) or IDs cleanly.
- **`json.loads` / `json.dumps`** parse LLM tool-call instructions and serialize context cleanly.
- **`sorted(..., key=lambda ...)` + token budgeting** ranks candidate memories by relevance score and packs only what fits inside `max_tokens`.

---

## Part 3: Walkthrough of `example_06.py`

In [example_06.py](example_06.py):
1. **Part A (Simple Basics):** Demonstrates a simple list comprehension (`[n * 2 for n in nums if n > 2]`), converting a JSON string to a Python `dict` with `json.loads()`, and sorting a small list of dicts by score.
2. **Part B (JSON Tool Calls & Token Budget Packing):**
   - Parses `raw_model_response` with `json.loads(...)` to inspect `"tool"` and `"args"`.
   - `select_memories_within_budget(memories, max_tokens)` sorts memories highest-score first using `sorted(..., key=lambda ...)`, checks each item's token cost, and adds it only if `used_tokens + cost <= max_tokens`.
   - Uses a list comprehension (`[m["id"] for m in packed]`) to print the chosen memory IDs, then formats them with `json.dumps(packed, indent=2)`.

---

## Part 4: Guide for `exercise_06.py`

Open [exercise_06.py](exercise_06.py) and implement two functions:
1. `extract_tool_names(raw_json_calls)`:
   - Loop through each string `raw` in `raw_json_calls`.
   - Try `data = json.loads(raw)` inside `try: ... except json.JSONDecodeError: continue`.
   - If `isinstance(data, dict)` and `"tool" in data`, append `str(data["tool"])` to your result list.
2. `summarize_user_turns(messages)`:
   - Write a list comprehension that inspects each `msg` in `messages`, keeps only `msg["role"] == "user"`, and collects `msg["content"].strip()`.

Run `example_06.py` and `exercise_06.py`:
```bash
python module_02_data_structures_and_tool_memory/lessons/lesson_06_comprehensions_json_and_context_windows/example_06.py
python module_02_data_structures_and_tool_memory/lessons/lesson_06_comprehensions_json_and_context_windows/exercise_06.py
```

---

## Common Pitfalls

1. **Using single quotes in JSON:** `json.loads("{'tool': 'search'}")` fails! Valid JSON requires double quotes `"`.
2. **Not catching `JSONDecodeError`:** LLMs sometimes add extra text or drop a closing `}`. Always wrap `json.loads()` in `try/except` in agent code.
3. **Overly complex comprehensions:** If a comprehension needs nested loops or complex error handling, use a normal `for` loop—readability wins.

### Quick Check Questions
1. What is the difference between `json.loads()` and `json.dumps()`?
2. Write a list comprehension that gets all uppercase names from `names = ["a", "b"]`.
3. How does `sorted(items, key=lambda x: x["score"], reverse=True)` help build an agent's context window?
