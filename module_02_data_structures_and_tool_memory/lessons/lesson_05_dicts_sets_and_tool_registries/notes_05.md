# Lesson 05: Dictionaries, Sets & Dynamic Tool Registries

---

## Glossary: Key Terms Used in This Lesson (With Explanations & Examples)

| Term | Plain-English Explanation | Concrete Example |
| :--- | :--- | :--- |
| **Dictionary (`dict`)** | A lookup table storing **key -> value** pairs inside `{ }`. Instead of searching by position (`0, 1, 2`), you look things up instantly by name. | `prices = {"coffee": 3.50, "tea": 2.50}` -> `prices["coffee"]` gives `3.5` |
| **Key & Value** | The **key** is the unique label you search by; the **value** is the data stored under that label. | In `{"search_kb": fn}`, `"search_kb"` is the key and `fn` is the value. |
| **`KeyError`** | The crash Python raises if you ask for `d["missing"]` when `"missing"` is not in the dictionary (or call `s.remove("missing")` on a set). | `{"a": 1}["b"]` -> `KeyError: 'b'` |
| **`.get(key, default)`** | Safe dictionary lookup: returns the value if `key` exists, or `default` (instead of crashing) if it does not. | `prices.get("juice", 0.0)` -> `0.0` |
| **`.items()` / `.keys()` / `.values()`** | Dictionary methods returning `(key, value)` pairs, all keys, or all values for looping. | `for k, v in prices.items(): ...` |
| **Set (`set`)** | An **unordered** collection of **unique, hashable** items. Duplicates are erased automatically, and membership checks (`in`) run in instant `O(1)` time. | `set(["a", "a", "b"])` -> `{"a", "b"}` |
| **`set()` vs. `{}`** | `{}` creates an **empty dictionary**; you must write `set()` to create an **empty set**. | `seen = set()` (empty set), `d = {}` (empty dict) |
| **`.add(item)`** | Set method that inserts **one** item into a `set` in place. If the item is already there, the set stays unchanged (no error, no duplicate). | `tags.add("rag")` |
| **`.update(iterable)`** | Set method that adds **multiple** items at once from a `list`, `tuple`, `str`, or another `set`. | `tags.update(["evals", "mcp"])` |
| **`.remove(item)` vs. `.discard(item)`** | Both delete an item from a set in place. **`.remove()` crashes with `KeyError`** if the item is missing; **`.discard()` safely does nothing**. | `tags.discard("old_tool")` (safe!) |
| **`.pop()` / `.clear()` (Set)** | `.pop()` removes and returns an arbitrary item from a non-empty set (raises `KeyError` if empty); `.clear()` removes all items. | `tags.clear()` -> `set()` |
| **Union (`A \| B` / `A.union(B)`)** | Combines all unique items from `A` **and** `B` into a brand-new set. | `{"a", "b"} \| {"b", "c"}` -> `{"a", "b", "c"}` |
| **Intersection (`A & B` / `A.intersection(B)`)** | Keeps only items present in **both** `A` and `B`. | `{"a", "b"} & {"b", "c"}` -> `{"b"}` |
| **Difference (`A - B` / `A.difference(B)`)** | Items present in `A` that are **missing** from `B`. Order matters (`A - B` != `B - A`). | `{"read", "delete"} - {"read"}` -> `{"delete"}` |
| **Symmetric Difference (`A ^ B`)** | Items in `A` or `B`, **but not in both** (mismatches between two sets). | `{"a", "b"} ^ {"b", "c"}` -> `{"a", "c"}` |
| **Subset / Superset (`<=`, `>=`, `.issubset()`)** | `A <= B` (`A.issubset(B)`) is `True` if every item of `A` is inside `B`. `A >= B` (`A.issuperset(B)`) means `A` contains all of `B`. | `{"read"} <= {"read", "search"}` -> `True` |
| **`.isdisjoint(other)`** | Returns `True` if two sets share **zero** items in common. | `{"read"}.isdisjoint({"delete"})` -> `True` |
| **`sorted(collection)`** | Built-in function returning a brand-new alphabetically/numerically ordered **`list`** from any collection (essential for unordered sets). | `sorted({"rag", "agents"})` -> `['agents', 'rag']` |
| **`in` / `not in`** | Membership check returning `True` or `False`—tests whether a key is in a `dict` or an item is in a `set`. | `if tool_name not in registry:` |
| **`O(1)` Lookup** | "Constant time"—checking `"x" in my_set` or `my_dict["x"]` takes roughly the same tiny fraction of a microsecond for 10 items or 1,000,000 items. | `"search_kb" in allowed_tools` |
| **Hashable / `frozenset`** | Any immutable value Python can turn into a quick lookup fingerprint (`str`, `int`, `tuple` of strings, `frozenset`). Lists and normal `set`s are mutable, so they are **not** hashable. | `("search_kb", "503")` is hashable; `["search_kb", "503"]` is **not**. |
| **First-Class Function** | In Python, functions are values just like strings or numbers—you can store a function inside a `dict` without calling it yet. | `reg = {"ping": ping_fn}` (no `()`!) -> call later via `reg["ping"]()` |
| **`Callable[[Arg], Return]`** | A type hint imported from `typing` describing a function's input and output types. | `Callable[[str], str]` = function taking 1 `str` and returning 1 `str` |
| **`!r` (`repr` Format)** | An f-string suffix that prints a value with Python quotes/brackets visible so strings like `'503 spikes'` stand out clearly in logs. | `arg = "hi"; f"{arg!r}"` -> `"'hi'"` |
| **Tool Registry** | A central `dict` mapping tool names (`"search_kb"`) to the Python functions an AI agent is allowed to call. | `registry["search_kb"]("503 spikes")` |
| **RBAC (Role-Based Access Control)** | Security rule limiting which tools a specific user role (e.g., `viewer` vs `admin`) is allowed to execute. | `viewer_tools = {"search_kb"}` |
| **Research Frontier** | In web-research agents, the list of candidate URLs waiting to be fetched—filtered through a `visited` set so no URL is scraped twice. | `if url not in visited_urls: ...` |

---

## Part 1: Core Python — Dictionaries, Sets & First-Class Functions

### 1.1 Why Dictionaries Exist (Think Like a Phonebook)
In Lesson 04, you stored items in a `list` and looked them up by position (`tasks[0]`).
Now imagine you have 50 agent tools. Nobody wants to remember: *"Wait, was `search_kb` at index 14 or index 15?"*
Instead, you want to look things up **by name**—just like looking up `"coffee"` on a menu to get `3.50`, or `"search_kb"` in a registry to get its Python function! That is what a **dictionary (`dict`)** does.

```python
menu_prices = {"coffee": 3.50, "tea": 2.50}
print(menu_prices["coffee"])   # 3.5
```
Let's read the syntax carefully:
- Curly braces `{ }` hold `key: value` pairs separated by commas.
- Each **key** in a dictionary must be unique (if you assign `"coffee"` again, it overwrites the old price).
- Adding or updating a key uses square brackets `=`:
  ```python
  menu_prices["matcha"] = 4.25   # Adds new key "matcha"
  menu_prices["coffee"] = 3.75   # Updates existing key "coffee"
  ```

### 1.2 Safe Lookup: `d[key]` vs. `d.get(key, default)`
Watch what happens if someone asks for `"juice"`, which is not on the menu:
```python
# menu_prices["juice"]              # CRASH! KeyError: 'juice'
price = menu_prices.get("juice", "Not on menu")
print(price)                        # 'Not on menu' (safe, no crash!)
```
If you omit the second argument (`menu_prices.get("juice")`), `.get()` returns `None` when the key is missing.

You can also check membership **before** reading:
```python
if "juice" in menu_prices:          # Checks KEYS of the dict (not values!)
    print(menu_prices["juice"])
```

### 1.3 Looping Over a Dictionary (`.keys()`, `.values()`, `.items()`)
```python
for item in menu_prices:                     # Loops over keys: "coffee", "tea"
    print(item)

for price in menu_prices.values():           # Loops over values only: 3.75, 2.5
    print(price)

for item, price in menu_prices.items():      # Unpacks both key AND value!
    print(f"{item}: ${price:.2f}")
```

---

### 1.4 Sets (`set`): Definition, Properties & Modification Methods

#### What Is a `set`? (Definition Stage)
A Python **`set`** is a built-in collection with **three defining rules**:
1. **Unique items only:** A set can never hold duplicates. If you add `"search_kb"` twice, Python keeps only one copy.
2. **Unordered (no index positions):** Unlike a `list`, a `set` has no "first" or "second" slot. Writing `my_set[0]` raises `TypeError: 'set' object is not subscriptable`.
3. **Fast `O(1)` lookup & hashable items only:** Python stores set items by a math fingerprint ("hash"), so `"search_kb" in my_set` is nearly instantaneous even with 100,000 items—but only **immutable (hashable)** values (`str`, `int`, `float`, `tuple` of strings) can go inside a set. Lists and dicts cannot.

#### How to Create Sets (and the `{}` Trap!)
```python
# 1. Literal curly braces (when at least 1 item is inside)
allowed = {"search_kb", "read_logs"}

# 2. Converting a list, tuple, or string with set(...) removes duplicates automatically
raw_tags = ["python", "agents", "python", "rag"]
unique_tags = set(raw_tags)          # {'python', 'agents', 'rag'}
unique_letters = set("abca")         # {'a', 'b', 'c'}

# 3. CRITICAL: Empty set vs. empty dictionary!
empty_dict = {}                      # Python creates a DICTIONARY, NOT a set!
empty_set = set()                    # ALWAYS write set() for an empty set!
print(type(empty_dict).__name__)     # dict
print(type(empty_set).__name__)      # set
```

#### Adding & Removing Items: `.add()`, `.update()`, `.remove()`, `.discard()`, `.pop()`, `.clear()`
Notice that sets do **not** have `.append()` (because there is no "end" of an unordered set!). Instead, Python gives you these exact methods:

**Example 1 — Adding one item (`.add()`) vs. adding many items (`.update()`):**
```python
tools = {"search_kb"}

tools.add("read_logs")               # Adds 1 item -> {'search_kb', 'read_logs'}
tools.add("read_logs")               # Already exists -> silently ignored (no duplicate!)

# `.update(iterable)` adds ALL items from a list, tuple, or another set in place
tools.update(["check_health", "search_kb", "list_services"])
print(sorted(tools))
```
**Output:**
```text
['check_health', 'list_services', 'read_logs', 'search_kb']
```
*(Why `sorted(tools)`? Because sets have no guaranteed print order, `sorted(...)` turns any set into a clean alphabetical `list` for readable output and deterministic tests!)*

**Example 2 — Safe vs. Strict Removal (`.discard()` vs. `.remove()`, `.pop()`, `.clear()`):**
```python
tools = {"search_kb", "read_logs", "restart_worker"}

# `.remove(x)` deletes x — BUT CRASHES with KeyError if x is missing!
tools.remove("restart_worker")       # OK, removes "restart_worker"
# tools.remove("restart_worker")     # CRASH! KeyError: 'restart_worker'

# `.discard(x)` deletes x if present, and DOES NOTHING if x is missing (safe!)
tools.discard("restart_worker")      # No error! Safe for cleanup code.
tools.discard("read_logs")           # Removes "read_logs"
print("After discard:", sorted(tools))

# `.pop()` removes and returns an arbitrary item (raises KeyError if set is empty)
removed_item = tools.pop()
print("Popped:", removed_item, "| Remaining:", tools)

# `.clear()` empties the entire set in place (leaving set(), NOT None)
tools.clear()
print("After clear:", tools)
```
**Output:**
```text
After discard: ['search_kb']
Popped: search_kb | Remaining: set()
After clear: set()
```

---

### 1.5 Set Math & Comparison Methods (`|`, `&`, `-`, `^`, `<=`, `>=`, `.isdisjoint()`)

Sets shine whenever you compare two groups—such as *"tools the agent requested"* vs. *"tools this user role is allowed to run"*.

Every set operation comes in **two forms**: a short **operator** (`|`, `&`, `-`, `^`) and a **named method** (`.union()`, `.intersection()`, `.difference()`, `.symmetric_difference()`).
- **Important difference:** Operators require **both sides** to be `set`s (`set_a | set_b`), whereas named methods accept **any iterable** on the right side (`set_a.union(["x", "y"])`)!

**Example 1 — All 4 Set Math Operations Side by Side:**
```python
requested = {"search_kb", "read_logs", "restart_worker"}
allowed   = {"search_kb", "read_logs", "view_metrics"}

# 1. UNION (| or .union): Everything in EITHER set (combined unique items)
print("Union (|):       ", sorted(requested | allowed))

# 2. INTERSECTION (& or .intersection): Only items present in BOTH sets
print("Intersection (&):", sorted(requested & allowed))

# 3. DIFFERENCE (- or .difference): In left set, NOT in right set (ORDER MATTERS!)
print("Requested - Allowed:", sorted(requested - allowed))   # Unauthorized requests!
print("Allowed - Requested:", sorted(allowed - requested))   # Allowed but unused!

# 4. SYMMETRIC DIFFERENCE (^ or .symmetric_difference): In ONE set only (mismatches!)
print("Sym Diff (^):    ", sorted(requested ^ allowed))
```
**Output:**
```text
Union (|):        ['read_logs', 'restart_worker', 'search_kb', 'view_metrics']
Intersection (&): ['read_logs', 'search_kb']
Requested - Allowed: ['restart_worker']
Allowed - Requested: ['view_metrics']
Sym Diff (^):     ['restart_worker', 'view_metrics']
```

**Example 2 — Relationship Checks (`.issubset()`, `.issuperset()`, `.isdisjoint()`):**
```python
required_for_task = {"search_kb", "read_logs"}
analyst_perms     = {"search_kb", "read_logs", "view_metrics"}
intern_perms      = {"search_kb"}
admin_only        = {"drop_db", "rotate_keys"}

# Subset (<= or .issubset): Does analyst have EVERY tool required for the task?
print("Analyst can run task? ", required_for_task.issubset(analyst_perms))   # True
print("Intern can run task?  ", required_for_task <= intern_perms)           # False

# Superset (>= or .issuperset): Does analyst_perms contain all of required_for_task?
print("Analyst covers reqs?  ", analyst_perms.issuperset(required_for_task)) # True

# Disjoint (.isdisjoint): Do intern_perms and admin_only share ZERO tools?
print("Zero overlap w/ admin?", intern_perms.isdisjoint(admin_only))         # True
```
**Output:**
```text
Analyst can run task?  True
Intern can run task?   False
Analyst covers reqs?   True
Zero overlap w/ admin? True
```

---

### 1.6 Storing Functions Inside a Dictionary (No Parentheses `()`!)
This is one of the coolest powers of Python—and it is used in every AI tool framework:
- Writing `tool_search_kb("503 spikes")` **calls** the function right now and gives you back a string.
- Writing `tool_search_kb` (with **no `()`**) refers to the **function itself** as an object!

```python
registry = {
    "search_kb": tool_search_kb,          # Stored for later — NOT called yet!
    "restart_worker": tool_restart_worker,
}

chosen_fn = registry["search_kb"]         # Grab the function out of the dict
output = chosen_fn("503 spikes")          # NOW call it with ()!
```

### 1.7 Decoding `from typing import Callable` and Nested Type Hints
Look at `example_05.py`—let's translate every piece of its type annotations into plain English:
```python
from typing import Callable

def dispatch_tool(
    tool_name: str,
    argument: str,
    registry: dict[str, Callable[[str], str]],
    allowed_tools: set[str],
    seen_calls: set[tuple[str, str]],
) -> str:
```
- `from typing import Callable`: imports the `Callable` type label from Python's built-in `typing` module.
- `Callable[[str], str]`: inside `[[input_types], return_type]` — means *"a function taking one `str` argument and returning one `str`"*.
- `registry: dict[str, Callable[[str], str]]`: *"a dictionary mapping string tool names to `(str) -> str` functions"*.
- `allowed_tools: set[str]`: *"a set of permitted tool-name strings"*.
- `seen_calls: set[tuple[str, str]]`: *"a set storing `(tool_name, argument)` 2-string tuples"*.
  *(Why `tuple[str, str]` instead of `list[str]`? Because tuples are **immutable and hashable**, so Python lets you put them inside a `set`, whereas lists are mutable and unhashable!)*

### 1.8 What Does `{arg!r}` Do in `print(f"Call ({name}, {arg!r}) -> {result}")`?
In an f-string:
- `{arg}` inserts the text directly: `503 spikes`
- `{arg!r}` calls Python's `repr(arg)`, showing quotes around strings: `'503 spikes'`!
Developers use `!r` in logs and debugging messages because it makes empty strings `''` or spaces `' 503 '` immediately visible.

---

## Part 2: Agentic AI Concepts Explained Simply (With Examples & Output)

### 2.1 Dynamic Tool Registries & The 3 Security Gates
In Lesson 03, `execute_tool` checked `if tool_name == "check_health": ... elif tool_name == "check_deploy": ...`. That works for 2 tools, but breaks down at 30 tools!
With a **Tool Registry (`dict`)**, adding a new tool is just adding one key-value pair to the dictionary—`dispatch_tool` never needs editing.

Before executing any tool requested by an LLM, a production runtime runs **3 deterministic gates**:
1. **Gate 1 — Unknown / Hallucinated Tool Check (`if tool_name not in registry:`):**
   LLMs sometimes invent plausible-sounding tools that do not exist (`"drop_database"`). Returning `"ERROR: Unknown tool ..."` lets the agent recover instead of crashing with `KeyError`.
2. **Gate 2 — RBAC Permission Guard (`if tool_name not in allowed_tools:`):**
   Suppose a read-only `"viewer"` user asks a question that tricks the agent into trying `"restart_worker"`. Checking `allowed_tools = {"search_kb"}` blocks unauthorized actions deterministically!
3. **Gate 3 — Duplicate-Call Deduplication (`if call_signature in seen_calls:`):**
   Agents stuck in loops often call the exact same tool with the exact same argument over and over (`("search_kb", "503 spikes")`). Recording `(tool_name, argument)` tuples in `seen_calls` skips redundant repeats while still allowing `("search_kb", "404 errors")` (different argument)!

### 2.2 Example 1: Safe Tool Dispatching with RBAC & Deduplication
Watch all 3 gates protect an agent runtime in just a few lines:

```python
def search_kb(query: str) -> str:
    return f"KB match for '{query}': Restart worker pool on 503 spikes."

def restart_worker(service: str) -> str:
    return f"Restarted worker for '{service}'."

registry = {"search_kb": search_kb, "restart_worker": restart_worker}
viewer_allowed = {"search_kb"}
seen_calls: set[tuple[str, str]] = set()

for tool, arg in [("search_kb", "503 spikes"), ("search_kb", "503 spikes"), ("restart_worker", "api")]:
    if tool not in registry:
        result = f"ERROR: Unknown tool '{tool}'"
    elif tool not in viewer_allowed:
        result = f"DENIED: '{tool}' not allowed"
    elif (tool, arg) in seen_calls:
        result = f"SKIPPED: Duplicate ({tool}, {arg!r})"
    else:
        seen_calls.add((tool, arg))
        result = registry[tool](arg)
    print(f"{tool} -> {result}")
```
**Output:**
```text
search_kb -> KB match for '503 spikes': Restart worker pool on 503 spikes.
search_kb -> SKIPPED: Duplicate ('search_kb', '503 spikes')
restart_worker -> DENIED: 'restart_worker' not allowed
```

### 2.3 Example 2: Filtering a Research Frontier While Preserving Order
Web-research agents discover candidate URLs in batches. Using a `set` (`visited`) for instant duplicate detection alongside a `list` (`new_urls`) preserves discovery order without scraping any URL twice:

```python
visited = {"https://docs.python.org"}
candidates = ["https://docs.python.org", "https://a.dev", "https://a.dev", "https://b.dev"]
new_urls = []

for url in candidates:
    if url not in visited:
        new_urls.append(url)
        visited.add(url)

print("To fetch:", new_urls)
print("Total visited:", len(visited))
```
**Output:**
```text
To fetch: ['https://a.dev', 'https://b.dev']
Total visited: 3
```

### 2.4 Example 3: Merging Role Permissions & Auditing Capability Gaps
Suppose an agent inherits base `"viewer"` tools, receives extra `"oncall"` tools via `.update()`, revokes a deprecated tool safely via `.discard()`, and checks whether a workflow's required tools are a subset (`<=`) of its effective permissions:

```python
effective_tools = {"search_kb", "read_logs"}
effective_tools.update(["check_health", "deprecated_ping"])  # Grant batch of tools
effective_tools.discard("deprecated_ping")                    # Safe removal (no crash if missing)

workflow_needs = {"search_kb", "check_health"}
missing = workflow_needs - effective_tools

print("Effective tools:", sorted(effective_tools))
print("Can run workflow?", workflow_needs.issubset(effective_tools))
print("Missing tools:", missing)
```
**Output:**
```text
Effective tools: ['check_health', 'read_logs', 'search_kb']
Can run workflow? True
Missing tools: set()
```

---

## Practice: Run the Example & Exercise

All step-by-step code explanations, syntax notes, and worked examples are documented directly inside the Python files:

```bash
python module_02_data_structures_and_tool_memory/lessons/lesson_05_dicts_sets_and_tool_registries/example_05.py
python module_02_data_structures_and_tool_memory/lessons/lesson_05_dicts_sets_and_tool_registries/exercise_05.py
```

---

## Common Pitfalls

1. **Writing `{}` for an empty `set`:** `{}` creates an empty `dict`! Always write `set()`.
2. **Indexing a `set` like `my_set[0]`:** Sets are unordered and have no positions (`TypeError: 'set' object is not subscriptable`). Use `sorted(my_set)` or loop with `for item in my_set:`.
3. **Using `.remove()` when an item might be missing:** `.remove("x")` raises `KeyError` if `"x"` isn't in the set—use `.discard("x")` for safe cleanup.
4. **Calling `.append()` on a `set`:** Lists use `.append()`, whereas sets use `.add()` (for 1 item) or `.update()` (for many items).
5. **Putting a `list` inside a `set`:** Lists are mutable and unhashable (`TypeError: unhashable type: 'list'`). Store a `tuple` like `("search_kb", "503")` instead.
6. **Calling functions during registration (`{"search": fn()}`):** Omit `()` so the function itself is stored (`{"search": fn}`).
7. **Using `d[key]` on untrusted input:** Raises `KeyError` on missing keys—check `key in d` or use `d.get(key, fallback)`.

### Quick Check Questions
1. What is the difference between `d["missing"]` and `d.get("missing", "default")`? *(Answer: `d["missing"]` crashes with `KeyError`; `.get()` safely returns `"default"`.)*
2. Why must an empty set be created with `set()` instead of `{}`? *(Answer: `{}` creates an empty dictionary.)*
3. What is the difference between `s.remove("x")` and `s.discard("x")` when `"x"` is not in `s`? *(Answer: `.remove("x")` raises `KeyError`; `.discard("x")` safely does nothing.)*
4. When do you use `s.add(x)` vs. `s.update(items)`? *(Answer: `.add(x)` inserts a single item; `.update(items)` adds all items from an iterable like a `list` or another `set`.)*
5. How do `A | B`, `A & B`, `A - B`, and `A ^ B` differ? *(Answer: `|` combines both sets; `&` keeps items in both; `-` keeps items in `A` not in `B`; `^` keeps items in one set only, excluding shared items.)*
6. What does `required.issubset(allowed)` (or `required <= allowed`) check? *(Answer: Whether every item in `required` is also present in `allowed`.)*
7. Why does `seen_calls` store `(tool_name, argument)` tuples instead of `[tool_name, argument]` lists? *(Answer: Tuples are immutable and hashable, so they can live inside a `set`; lists cannot.)*
8. What does `from typing import Callable` + `Callable[[str], str]` describe? *(Answer: A function taking one `str` argument and returning one `str`.)*
