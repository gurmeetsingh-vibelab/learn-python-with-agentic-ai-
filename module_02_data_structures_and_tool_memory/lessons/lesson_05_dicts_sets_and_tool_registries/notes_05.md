# Lesson 05: Dictionaries, Sets & Dynamic Tool Registries

---

## Part 1: Core Python — Dictionaries, Sets & Dynamic Tool Registries

### Dictionaries (`dict`) — Key-Value Lookup Tables
A **dictionary** (`dict`) works like a real phonebook or dictionary: you look up a **key** (like `"alice"`) to instantly get its **value** (like `"555-0101"`). Dictionaries use curly braces `{key: value}`.

```python
prices = {"apple": 1.20, "banana": 0.50}

print(prices["apple"])            # 1.2
print(prices.get("mango", 0.0))   # 0.0 (safe! avoids KeyError if "mango" is missing)

prices["orange"] = 0.80           # Add a new key-value pair
```
- **Why `.get(key, default)` matters:** Accessing `prices["mango"]` crashes your program with `KeyError` if `"mango"` is absent. Using `prices.get("mango", 0.0)` returns `0.0` safely!
- Check if a key exists with `in`: `if "apple" in prices:`

### Sets (`set`) — Unique Unordered Collections
A **set** (`set`) stores **unique items only** (duplicates are automatically removed) and makes membership checks (`x in my_set`) super fast.

```python
tags = {"python", "ai", "python"}
print(tags)                # {"python", "ai"}  (duplicate removed)

tags.add("agents")         # Add a new item
print("ai" in tags)        # True

# Empty set MUST use set(), NOT {} (because {} creates an empty dict!)
empty_set = set()
```

Set math makes comparisons effortless:
- **Difference (`a - b`):** Items in `a` that are NOT in `b`.
- **Intersection (`a & b`):** Items present in both `a` and `b`.

---

## Part 2: Why This Matters in Agentic AI

In Module 01, we used `if tool_name == ...` chains to call tools. That does not scale when an enterprise agent has 30+ tools!
Instead, real agent frameworks use **dictionaries** and **sets**:
- **`dict` as Message Objects:** Chat APIs represent each turn as `{"role": "user", "content": "Check order #123"}`.
- **`dict` as a Dynamic Tool Registry:** Map tool names directly to Python functions (`{"search_kb": tool_search_kb}`) for instant `O(1)` lookup—no giant `if/elif` chains!
- **`set` for RBAC Permissions:** Store allowed tools per user role (`viewer_tools = {"search_kb"}`) and block unauthorized actions (`if tool_name not in allowed_tools:`).
- **`set` for Deduplication:** Track `visited_urls` or `seen_calls` so a research agent never scrapes the same URL or runs the exact same tool call twice in a loop.

---

## Part 3: Walkthrough of `example_05.py`

In [example_05.py](example_05.py):
1. **Part A (Simple Basics):** Shows a plain `dict` contact/price lookup using `.get()`, adding a new entry, and using a `set` to deduplicate tags and compute set difference (`-`).
2. **Part B (Dynamic Tool Registry & RBAC):**
   - `registry` maps `"search_kb"` -> `tool_search_kb` and `"restart_worker"` -> `tool_restart_worker`. Notice we store the function itself (without `()`), then call `tool_fn(argument)` when dispatching!
   - `dispatch_tool(...)` checks 3 safety gates in order:
     1. Does the tool exist in `registry`? (Catches hallucinated tool names.)
     2. Is the tool in `allowed_tools`? (Enforces role permissions.)
     3. Is `(tool_name, argument)` already in `seen_calls`? (Prevents infinite duplicate loops.)

---

## Part 4: Guide for `exercise_05.py`

Open [exercise_05.py](exercise_05.py) and implement two functions:
1. `find_unauthorized_tools(requested_tools, allowed_tools)`:
   - Convert `requested_tools` to a `set(...)` and subtract `allowed_tools` (`set(requested_tools) - allowed_tools`).
2. `filter_unvisited_urls(candidate_urls, visited_urls)`:
   - Create an empty result list `new_urls = []`.
   - Loop through `url` in `candidate_urls`: if `url not in visited_urls`, append `url` to `new_urls` **and** call `visited_urls.add(url)` so duplicates later in the same list are also skipped!

Run `example_05.py` and `exercise_05.py`:
```bash
python module_02_data_structures_and_tool_memory/lessons/lesson_05_dicts_sets_and_tool_registries/example_05.py
python module_02_data_structures_and_tool_memory/lessons/lesson_05_dicts_sets_and_tool_registries/exercise_05.py
```

---

## Common Pitfalls

1. **KeyError on LLM-generated tool names:** Never assume an LLM outputs a valid tool name—always check `if tool_name not in registry:` or use `.get()`.
2. **Creating an empty set with `{}`:** `{}` creates an empty `dict`, NOT a `set`! Always write `set()`.
3. **Putting `()` when registering a function:** Write `{"search": search_fn}` (stores the function), NOT `{"search": search_fn()}` (calls it immediately!).

### Quick Check Questions
1. Why is `registry.get(tool_name)` safer than `registry[tool_name]` when dispatching LLM tool calls?
2. How do you create an empty `set` in Python?
3. How does `set` difference (`requested - allowed`) help enforce agent security?
