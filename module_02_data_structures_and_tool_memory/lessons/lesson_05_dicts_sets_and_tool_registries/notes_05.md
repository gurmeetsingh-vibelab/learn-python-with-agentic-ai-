# Lesson 05: Dictionaries, Sets & Dynamic Tool Registries

---

## Glossary: Key Terms Used in This Lesson (With Explanations & Examples)

| Term | Plain-English Explanation | Concrete Example |
| :--- | :--- | :--- |
| **Dictionary (`dict`)** | A lookup table storing **key -> value** pairs inside `{ }`. Instead of searching by position (`0, 1, 2`), you look things up instantly by name. | `prices = {"coffee": 3.50, "tea": 2.50}` -> `prices["coffee"]` gives `3.5` |
| **Key & Value** | The **key** is the unique label you search by; the **value** is the data stored under that label. | In `{"search_kb": fn}`, `"search_kb"` is the key and `fn` is the value. |
| **`KeyError`** | The crash Python raises if you ask for `d["missing"]` when `"missing"` is not in the dictionary. | `{"a": 1}["b"]` -> `KeyError: 'b'` |
| **`.get(key, default)`** | Safe dictionary lookup: returns the value if `key` exists, or `default` (instead of crashing) if it does not. | `prices.get("juice", 0.0)` -> `0.0` |
| **Set (`set`)** | An unordered collection that keeps **only unique items** (duplicates are erased automatically) and checks membership in instant `O(1)` time. | `set(["a", "a", "b"])` -> `{"a", "b"}` |
| **`O(1)` Lookup** | "Constant time"—checking `"x" in my_set` or `my_dict["x"]` takes roughly the same tiny fraction of a microsecond for 10 items or 1,000,000 items. | `"search_kb" in allowed_tools` |
| **Hashable** | Any immutable value Python can turn into a quick lookup fingerprint (`str`, `int`, `tuple` of strings). Only hashable values can be `dict` keys or `set` items! | `("search_kb", "503")` is hashable; `["search_kb", "503"]` is **not**. |
| **Set Difference (`A - B`)** | Items present in set `A` that are **missing** from set `B`. Great for catching unauthorized requests. | `{"read", "delete"} - {"read"}` -> `{"delete"}` |
| **First-Class Function** | In Python, functions are values just like strings or numbers—you can store a function inside a `dict` without calling it yet. | `reg = {"ping": ping_fn}` (no `()`!) -> call later via `reg["ping"]()` |
| **`Callable[[Arg], Return]`** | A type hint imported from `typing` describing a function's input and output types. | `Callable[[str], str]` = function taking 1 `str` and returning 1 `str` |
| **`!r` (`repr` Format)** | An f-string suffix that prints a value with Python quotes/brackets visible so strings like `'503 spikes'` stand out clearly in logs. | `arg = "hi"; f"{arg!r}"` -> `"'hi'"` |
| **Tool Registry** | A central `dict` mapping tool names (`"search_kb"`) to the Python functions an AI agent is allowed to call. | `registry["search_kb"]("503 spikes")` |
| **RBAC (Role-Based Access Control)** | Security rule limiting which tools a specific user role (e.g., `viewer` vs `admin`) is allowed to execute. | `viewer_tools = {"search_kb"}` |
| **Research Frontier** | In web-research agents, the list of candidate URLs waiting to be fetched—filtered through a `visited` set so no URL is scraped twice. | `if url not in visited_urls: ...` |

---

## Part 1: Core Python — Every Concept & Syntax Used in Lesson 05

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

### 1.3 Looping Over a Dictionary
```python
for item in menu_prices:                     # Loops over keys: "coffee", "tea"
    print(item)

for item, price in menu_prices.items():      # Unpacks both key AND value!
    print(f"{item}: ${price:.2f}")
```

### 1.4 Sets (`set`) — Uniqueness, `.add()`, and Empty Set Syntax
Suppose an agent scrapes links and collects `["python", "agents", "python", "rag"]`. How do you erase duplicates and check fast if `"rag"` was already seen?

Use a **`set`**:
```python
raw_tags = ["python", "agents", "python", "rag"]
unique_tags = set(raw_tags)     # Converts list -> set: {'python', 'agents', 'rag'}
unique_tags.add("evals")        # Notice sets use .add(), NOT .append()!
print("rag" in unique_tags)     # True (instant lookup!)
```
**Two crucial details every Python developer must know about sets:**
1. **Empty set vs. empty dict:**
   ```python
   empty_dict = {}     # Python creates a DICTIONARY!
   empty_set = set()   # ALWAYS write set() for an empty set!
   ```
2. **Sets have NO guaranteed order:**
   If you print `unique_tags`, Python can display the items in any order! That is why line 57 of `example_05.py` wraps it in **`sorted(unique_tags)`**—`sorted(...)` turns any collection into an alphabetically ordered **`list`** (`['agents', 'python', 'rag']`).

### 1.5 Set Math (`-`, `&`, `|`) for Permissions & Diffs
Sets shine when comparing two groups of permissions or items:
```python
requested = {"read_logs", "write_config", "delete_db"}
allowed   = {"read_logs", "search_kb"}

print(requested - allowed)   # Difference:   {'write_config', 'delete_db'} (unauthorized!)
print(requested & allowed)   # Intersection: {'read_logs'} (present in BOTH!)
print(requested | allowed)   # Union:        all unique items combined
```

### 1.6 Storing Functions Inside a Dictionary (No Parentheses `()`!)
This is one of the coolest powers of Python—and it's used in every AI tool framework:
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
Look at lines 7 and 23–25 of `example_05.py`—let's translate every piece into plain English:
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
- `Callable[[str], str]`: inside `[ [input_types], return_type ]` — means *"a function taking one `str` argument and returning one `str`"*.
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

## Part 2: Agentic AI Concepts Explained Simply

### 2.1 Why Dynamic Tool Registries Replace Giant `if/elif` Chains
In Lesson 03, `execute_tool` checked `if tool_name == "check_health": ... elif tool_name == "check_deploy": ...`. That works for 2 tools, but breaks down at 30 tools!
With a **Tool Registry (`dict`)**, adding a new tool is just adding one key-value pair to the dictionary—`dispatch_tool` never needs editing.

### 2.2 The 3 Security & Reliability Gates Before Running Any Tool
When an LLM asks to call a tool (`tool_name`, `argument`), never execute it blindly! Run 3 deterministic checks first:
1. **Gate 1 — Unknown / Hallucinated Tool Check (`if tool_name not in registry:`):**
   LLMs sometimes invent plausible-sounding tools that do not exist (`"drop_database"`). Returning `"ERROR: Unknown tool ..."` lets the agent recover instead of crashing with `KeyError`.
2. **Gate 2 — RBAC Permission Guard (`if tool_name not in allowed_tools:`):**
   Suppose a read-only `"viewer"` user asks a question that tricks the agent into trying `"restart_worker"`. Checking `allowed_tools = {"search_kb"}` blocks unauthorized actions deterministically!
3. **Gate 3 — Duplicate-Call Deduplication (`if call_signature in seen_calls:`):**
   Agents stuck in loops often call the exact same tool with the exact same argument over and over (`("search_kb", "503 spikes")`). Recording `(tool_name, argument)` tuples in `seen_calls` skips redundant repeats while still allowing `("search_kb", "404 errors")` (different argument)!

---

## Part 3: Line-by-Line Walkthrough of `example_05.py`

Open [example_05.py](example_05.py) and trace what happens:

1. **Part A (`Simple Dict & Set Basics`, Lines 50–58):**
   - Creates `menu_prices = {"coffee": 3.50, "tea": 2.50}`.
   - Prints `menu_prices["coffee"]` (`3.5`) and `menu_prices.get("juice", "Not on menu")` (`Not on menu`).
   - Converts `raw_tags` to `set(raw_tags)` (removing the duplicate `"python"`) and prints `sorted(unique_tags)` (`['agents', 'python', 'rag']`).
   - Computes `{"read", "write"} - {"read"}` -> `{'write'}`.

2. **Part B (`Dynamic Tool Registry & RBAC`, Lines 63–81):**
   - Builds `registry` mapping `"search_kb"` -> `tool_search_kb` and `"restart_worker"` -> `tool_restart_worker`.
   - Sets `viewer_permissions = {"search_kb"}` and `seen_calls = set()`.
   - Loops `for name, arg in test_calls:` (unpacking each 2-item tuple from `test_calls`):
     - Call 1 `("search_kb", "503 spikes")`: passes all 3 gates -> adds tuple to `seen_calls` -> runs `tool_search_kb("503 spikes")` -> returns KB match!
     - Call 2 `("search_kb", "503 spikes")`: passes Gates 1 & 2, **caught by Gate 3** (`call_signature in seen_calls`) -> returns `SKIPPED`!
     - Call 3 `("restart_worker", "billing-api")`: exists in `registry`, **caught by Gate 2** (`not in viewer_permissions`) -> returns `DENIED`!
     - Call 4 `("drop_database", "prod")`: **caught by Gate 1** (`not in registry`) -> returns `ERROR: Unknown tool`!

---

## Part 4: Step-by-Step Guide for `exercise_05.py`

Open [exercise_05.py](exercise_05.py). You will implement two functions:

### Task 1: `find_unauthorized_tools(requested_tools: list[str], allowed_tools: set[str]) -> set[str]`
- **Goal:** Find every tool in `requested_tools` that is NOT in `allowed_tools`.
- **Worked Example:**
  `requested_tools = ["read", "write", "delete"]`, `allowed_tools = {"read", "search"}`
  1. Convert the list to a set: `set(requested_tools)` -> `{"read", "write", "delete"}`.
  2. Subtract `allowed_tools`: `{"read", "write", "delete"} - {"read", "search"}` -> `{"write", "delete"}`.
- **One-line solution:** `return set(requested_tools) - allowed_tools`.

### Task 2: `filter_unvisited_urls(candidate_urls: list[str], visited_urls: set[str]) -> list[str]`
- **Why not just `list(set(candidate_urls) - visited_urls)`?**
  Two reasons! First, `set` destroys the original order (`["https://a.dev", "https://b.dev"]` could come out backwards). Second, `run_checks()` asserts that `visited_urls` itself was updated to include the newly seen URLs!
- **Worked Example:**
  Start with `visited = {"https://docs.python.org"}`, `candidate_urls = ["https://docs.python.org", "https://a.dev", "https://a.dev", "https://b.dev"]`:
  1. `"https://docs.python.org"`: already in `visited` -> skip!
  2. First `"https://a.dev"`: NOT in `visited` -> append to `new_urls` AND `visited.add("https://a.dev")`.
  3. Second `"https://a.dev"`: NOW in `visited` -> skip!
  4. `"https://b.dev"`: NOT in `visited` -> append to `new_urls` AND `visited.add("https://b.dev")`.
  - Returns `["https://a.dev", "https://b.dev"]`, and `visited` now holds all 3 unique URLs!

Run both files:
```bash
python module_02_data_structures_and_tool_memory/lessons/lesson_05_dicts_sets_and_tool_registries/example_05.py
python module_02_data_structures_and_tool_memory/lessons/lesson_05_dicts_sets_and_tool_registries/exercise_05.py
```

---

## Common Pitfalls

1. **Writing `{}` for an empty `set`:** `{}` creates an empty `dict`! Always write `set()`.
2. **Calling functions during registration (`{"search": fn()}`):** Omit `()` so the function itself is stored (`{"search": fn}`).
3. **Using `d[key]` on untrusted input:** Raises `KeyError` on missing keys—check `key in d` or use `d.get(key, fallback)`.
4. **Calling `.append()` on a `set`:** Lists use `.append()`, whereas sets use `.add()` (`AttributeError: 'set' object has no attribute 'append'`).
5. **Using a `set` when order matters:** Sets do not preserve insertion order; keep a `list` for order and a `set` for fast deduplication.

### Quick Check Questions
1. What is the difference between `d["missing"]` and `d.get("missing", "default")`? *(Answer: `d["missing"]` crashes with `KeyError`; `.get()` safely returns `"default"`.)*
2. What does `from typing import Callable` + `Callable[[str], str]` describe? *(Answer: A function taking one `str` argument and returning one `str`.)*
3. Why must an empty set be created with `set()` instead of `{}`? *(Answer: `{}` creates an empty dictionary.)*
4. Why does `seen_calls` store `(tool_name, argument)` tuples instead of `[tool_name, argument]` lists? *(Answer: Tuples are immutable and hashable, so they can live inside a `set`; lists cannot.)*
5. What does `{arg!r}` print when `arg = "hello"`? *(Answer: `'hello'` — with quotes via `repr()`.)*
