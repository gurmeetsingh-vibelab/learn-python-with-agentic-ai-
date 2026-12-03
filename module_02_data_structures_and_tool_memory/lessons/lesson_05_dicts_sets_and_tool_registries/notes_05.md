# Lesson 05: Dictionaries, Sets & Dynamic Tool Registries

---

## Part 1: Core Python — Dictionaries (`dict`) & Sets (`set`)

### 1.1 Dictionaries (`dict`) — Fast Key-Value Mapping
A `dict` maps unique **keys** to **values** using curly braces `{key: value}`. Behind the scenes, Python uses a hash table, so looking up `registry["search_kb"]` takes constant `O(1)` time whether the dict has 5 keys or 50,000 keys!

```python
tool_meta = {"name": "search_kb", "risk": "low", "timeout_s": 5}

# Reading values
print(tool_meta["name"])                 # 'search_kb' (raises KeyError if missing!)
print(tool_meta.get("retries", 3))       # 3 (safe fallback if key is absent)

# Updating / adding
tool_meta["timeout_s"] = 10              # Updates existing key
tool_meta["enabled"] = True              # Adds new key
```

**Iterating Over a `dict`:**
```python
for key in tool_meta:                    # Keys only
    print(key)

for key, value in tool_meta.items():     # Both key and value together!
    print(f"{key} => {value}")
```

**Merging & Counting Safely:**
```python
counts = {}
for status in ["ok", "error", "ok"]:
    counts[status] = counts.get(status, 0) + 1
# counts -> {'ok': 2, 'error': 1}
```

### 1.2 Sets (`set`) — Unique Elements & Fast Membership
A `set` stores **only unique, hashable items** in no guaranteed order:
```python
tags = {"rag", "mcp", "rag"}   # {'rag', 'mcp'} — duplicates silently removed
tags.add("evals")
print("mcp" in tags)           # True (O(1) instant check!)

# CRITICAL SYNTAX RULE:
empty_dict = {}                # This is a DICT!
empty_set = set()              # Always use set() for an empty set!
```

**Set Algebra (Incredibly Useful for Permissions & Diffs):**
```python
requested = {"read_logs", "delete_db", "search_kb"}
allowed = {"read_logs", "search_kb"}

print(requested - allowed)    # Difference: {'delete_db'} (unauthorized!)
print(requested & allowed)    # Intersection: {'read_logs', 'search_kb'} (permitted!)
print(requested | {"ping"})   # Union: all combined unique items
```

---

## Part 2: Why This Matters in Agentic AI

Dictionaries and sets eliminate brittle boilerplate across every layer of an AI agent:

1. **Dynamic Tool Registry (`dict`):**
   - Instead of writing 20 `elif tool_name == "...":` branches, map tool names directly to Python functions (`{"search_kb": tool_search_kb}`).
   - Notice we store the function object **without `()`** so it only executes when `registry[tool_name](arg)` is called!
2. **Defending Against Hallucinated Tools:**
   - LLMs occasionally invent tool names that don't exist (`"drop_database"`). Checking `if tool_name not in registry:` catches hallucinations cleanly instead of crashing with `KeyError`.
3. **Role-Based Access Control (`set`):**
   - Define allowed tools per role (`viewer_tools = {"search_kb"}`) and check `tool_name in allowed_tools` before running *any* tool.
4. **Loop & Scraper Deduplication (`set`):**
   - Keep `visited_urls = set()` or `seen_calls = set()` (storing `(tool_name, argument)` tuples) so an agent never wastes steps repeating identical calls.

---

## Part 3: Walkthrough of `example_05.py`

In [example_05.py](example_05.py):
1. **Part A (`Simple Dict & Set Basics`):**
   - Looks up `"coffee"` directly, uses `.get("juice", "Not on menu")` safely, deduplicates `["python", "agents", "python", "rag"]` with `set()`, and shows `{"read", "write"} - {"read"}`.
2. **Part B (`Dynamic Tool Registry, RBAC & Loop Deduplication`):**
   - Registers `tool_search_kb` and `tool_restart_worker` inside `registry`.
   - `dispatch_tool(...)` runs 3 deterministic gates before calling `tool_fn(argument)`:
     1. Unknown tool? -> returns `"ERROR: Unknown tool ..."`
     2. Not in `allowed_tools`? -> returns `"DENIED: Role lacks permission ..."`
     3. `(tool_name, argument)` already in `seen_calls`? -> returns `"SKIPPED: Duplicate call ..."`
     4. Otherwise adds signature to `seen_calls` and invokes `registry[tool_name](argument)`.

---

## Part 4: Guide for `exercise_05.py`

In [exercise_05.py](exercise_05.py), implement two functions:

1. **`find_unauthorized_tools(requested_tools, allowed_tools)`**
   - Convert `requested_tools` (a `list[str]`) to a `set`, then subtract `allowed_tools`:
     `return set(requested_tools) - allowed_tools`.

2. **`filter_unvisited_urls(candidate_urls, visited_urls)`**
   - Preserve original order! Since `set` does not preserve order, iterate over `candidate_urls` with a `for` loop, keep an output `list`, and check `if url not in visited_urls:`: append to output **and** call `visited_urls.add(url)`.
   - That handles both previously visited URLs AND duplicates within `candidate_urls` itself!

Run both files:
```bash
python module_02_data_structures_and_tool_memory/lessons/lesson_05_dicts_sets_and_tool_registries/example_05.py
python module_02_data_structures_and_tool_memory/lessons/lesson_05_dicts_sets_and_tool_registries/exercise_05.py
```

---

## Common Pitfalls

1. **Writing `{}` expecting an empty `set`:** `{}` creates an empty `dict`! Use `set()`.
2. **Adding `()` when storing functions in a registry:** `{"ping": ping_fn()}` calls `ping_fn` immediately and stores its string return value instead of the callable function!
3. **Using `d[key]` on untrusted LLM JSON:** Always check `key in d` or use `d.get(key)` so missing fields don't raise `KeyError`.

### Quick Check Questions
1. What is the difference between `d["missing"]` and `d.get("missing", "default")`? *(Answer: `d["missing"]` raises `KeyError`; `.get()` returns `"default"`.)*
2. Why should `seen_calls` store `(tool_name, arg)` tuples rather than just `tool_name`? *(Answer: Calling `search_kb("a")` then `search_kb("b")` is valid; only repeating the same tool AND same arguments is a duplicate.)*
3. What does `{"a", "b", "c"} - {"b"}` evaluate to? *(Answer: `{"a", "c"}`.)*
