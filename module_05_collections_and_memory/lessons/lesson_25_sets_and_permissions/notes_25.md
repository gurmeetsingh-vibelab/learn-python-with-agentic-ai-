# Lesson 25: Sets & Permissions

**Lesson Goal:** Track unique items with sets (`set()`), enforce RBAC tool permissions using set math (`&`, `-`, `|`), deduplicate visited URLs in $O(1)$ lookup time, and sort results safely with `sorted()`.  
**Estimated Time:** 20–25 minutes  
**Prerequisites:** Modules 01–04 + Lessons 21–24 (lists, tuples, dicts, `in`, `for` loops)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **Set** | An **unordered** collection of **unique** hashable items. | A guest list where duplicate names vanish automatically. | `tools = {"read", "search"}` |
| **`set()` vs `{}`** | `set()` creates an empty set; `{}` creates an empty **dict**! | An empty basket vs. an empty phonebook. | `visited = set()` |
| `.add(x)` | Adds item `x` if it is not already in the set. | Stamping a wristband at the door. | `visited.add(url)` |
| `.discard(x)` | Removes `x` if present; does *nothing* (no crash) if missing. | Crossing a name off a list if it's even there. | `visited.discard(old_url)` |
| **$O(1)$ membership** | Checking `x in my_set` takes roughly constant time at any size. | Checking a locker number directly instead of opening every locker. | `if tool in allowed:` |
| **Hashable** | Immutable enough to have a fixed lookup fingerprint (`str`, `int`, `tuple`). | A barcode that never changes after printing. | `list`/`dict` are *not* hashable |
| **Intersection (`a & b`)** | Items present in **both** sets. | Tools a user asked for *and* is allowed to run. | `requested & allowed` |
| **Difference (`a - b`)** | Items in `a` that are **not** in `b`. | Tools a user asked for that must be blocked. | `requested - allowed` |
| **Union (`a \| b`)** | All unique items from **either** set combined. | Merging two teams' tool catalogs with no duplicates. | `viewer_tools \| ops_tools` |
| `sorted(s)` | Returns a new sorted **list** from any set (since sets have no order). | Printing a guest list alphabetically. | `sorted(allowed)` |

---

## Part 1: Core Python — Step by Step

### 1.1 `set()` removes duplicates automatically (and never use `{}`!)
```python
codes = set(["503", "404", "503", "429"])
empty_set = set()
empty_dict = {}
print(type(empty_set).__name__, type(empty_dict).__name__)
print(sorted(codes))
```
Output:
```text
set dict
['404', '429', '503']
```
Because sets are unordered, wrap them in `sorted(...)` whenever you want predictable printable output.

### 1.2 Adding and safely discarding items
```python
visited = set()
visited.add("https://a.test")
visited.add("https://a.test")   # duplicate ignored!
visited.discard("https://nope.test")  # no error!
print(len(visited), sorted(visited))
```
Output:
```text
1 ['https://a.test']
```

### 1.3 Fast $O(1)$ membership checks
```python
allowed = {"read_kb", "get_status", "create_ticket"}
print("read_kb" in allowed)
print("delete_db" in allowed)
```
Output:
```text
True
False
```
Checking `x in list` scans items one by one ($O(n)$). Checking `x in set` jumps straight to a hash slot ($O(1)$) — hugely faster when checking thousands of URLs or permissions.

### 1.4 Set math: `&`, `-`, and `|`
```python
allowed = {"read", "search"}
requested = {"search", "delete"}
print("allow:", sorted(requested & allowed))
print("block:", sorted(requested - allowed))
print("union:", sorted(requested | allowed))
```
Output:
```text
allow: ['search']
block: ['delete']
union: ['delete', 'read', 'search']
```

---

## Part 2: Agentic AI Connection

Sets power two everyday guardrails in production AI agents:

1. **Role-Based Access Control (RBAC):** Represent what a role may execute as `allowed_tools` and what the model proposed as `requested_tools`. Two single-character operators (`&` and `-`) immediately split safe calls from blocked calls.
2. **Visited-URL deduplication:** When a research agent follows links across documentation pages, a `visited_urls = set()` prevents infinite re-fetch loops and saves API budget.

```python
allowed = {"search_kb", "get_status"}
proposed = {"search_kb", "drop_table"}
blocked = proposed - allowed
if blocked:
    print(f"[GUARD] Blocked unauthorized tool(s): {sorted(blocked)}")
```
Output:
```text
[GUARD] Blocked unauthorized tool(s): ['drop_table']
```

---

## Part 3: Line-by-Line Walkthrough of `example_25.py`

1. **Permission sets (Lines 6–8):** Defines `viewer_tools`, `ops_tools`, and `requested_tools` as flat sets of tool-name strings.
2. **Set math (Lines 11–13):**
   - `all_known_tools = viewer_tools | ops_tools` combines both catalogs (`5` unique tools).
   - `allowed_for_viewer = requested_tools & viewer_tools` yields `{'search_kb'}`.
   - `blocked_for_viewer = requested_tools - viewer_tools` yields `{'restart_service', 'delete_database'}`.
3. **Printing in stable order (Lines 15–17):** Wraps every set in `sorted(...)` so output never jumps around between runs.
4. **$O(1)$ registry check (Lines 20–24):** Checks `'delete_database' in all_known_tools` and prints that it is unknown and denied.
5. **URL deduplication loop (Lines 27–43):** Starts `visited_urls = set()` (not `{}`!), loops through a 5-URL `crawl_queue` with 2 duplicates, skips repeats, adds new URLs with `.add()`, and counts skipped fetches.
6. **Safe `.discard()` & summary (Lines 46–48):** Discards an absent URL cleanly with zero errors and prints the 3 unique sorted URLs.

### Set Math Truth Table (from `example_25.py`)

| Expression | Meaning | Result (Sorted) |
| :--- | :--- | :--- |
| `viewer_tools \| ops_tools` | Union (all known tools) | `['get_status', 'read_ticket', 'restart_service', 'rollback_deploy', 'search_kb']` |
| `requested_tools & viewer_tools` | Intersection (allowed) | `['search_kb']` |
| `requested_tools - viewer_tools` | Difference (blocked) | `['delete_database', 'restart_service']` |

### Exact Output of `example_25.py`

```text
=== RBAC Tool Permission Sets ===
All known tools (sorted): ['get_status', 'read_ticket', 'restart_service', 'rollback_deploy', 'search_kb']
Viewer allowed          : ['search_kb']
Viewer blocked          : ['delete_database', 'restart_service']
Tool 'delete_database' is UNKNOWN and denied!

=== Visited-URL Deduplication ===
  [FETCH] Visiting: https://docs.example.com/auth
  [FETCH] Visiting: https://docs.example.com/api
  [SKIP] Duplicate: https://docs.example.com/auth
  [FETCH] Visiting: https://docs.example.com/limits
  [SKIP] Duplicate: https://docs.example.com/api

Unique URLs fetched: 3 | Duplicates skipped: 2
Sorted visited URLs: ['https://docs.example.com/api', 'https://docs.example.com/auth', 'https://docs.example.com/limits']
```

---

## Part 4: Common Errors & Fixes

### 1. Creating an empty set with `{}` -> `AttributeError`
```python
s = {}
print(type(s))
s.add('read')
```
Output: `<class 'dict'>`  
Verbatim Python 3.12 error: `AttributeError: 'dict' object has no attribute 'add'`  
**Fix:** Always create an empty set with `s = set()`.

### 2. Indexing into a set -> `TypeError`
```python
s = {'read', 'search'}
print(s[0])
```
Verbatim Python 3.12 error: `TypeError: 'set' object is not subscriptable`  
**Fix:** Sets have no index order. Convert with `sorted(s)[0]` if you need ordered access.

### 3. Putting an unhashable list inside a set -> `TypeError`
```python
s = {['read']}
```
Verbatim Python 3.12 error: `TypeError: unhashable type: 'list'`  
**Fix:** Store immutable/hashable items only (strings, ints, or tuples like `('read',)`).

### 4. Removing a missing item with `.remove()` -> `KeyError`
```python
s = {'read'}
s.remove('delete')
```
Verbatim Python 3.12 error: `KeyError: 'delete'`  
**Fix:** Use `s.discard('delete')` when the item might not be present.

### 5. Putting an unhashable dict inside a set -> `TypeError`
```python
s = {{'a': 1}}
```
Verbatim Python 3.12 error: `TypeError: unhashable type: 'dict'`  
**Fix:** Extract a hashable identifier (like a URL string or tuple of strings) to store in the set.

---

## Part 5: Quick Check Quiz

1. What is the type of `{}` in Python?
2. Which set operator gives tools that are in `requested` AND in `allowed`?
3. Why should you prefer `.discard(x)` over `.remove(x)` when cleaning a set?
4. Why can't you index a set with `my_set[0]`?
5. What type does `sorted(my_set)` return?

<details>
<summary><b>Click to reveal answers</b></summary>

1. `dict` — you must use `set()` for an empty set.
2. `&` (intersection): `requested & allowed`.
3. `.discard(x)` silently does nothing if `x` is missing, while `.remove(x)` raises `KeyError`.
4. Sets are unordered collections, so items have no fixed position `0`.
5. A `list` containing the set's unique items in sorted order.

</details>

### Mini Extension Challenge
Add `admin_only = ops_tools - viewer_tools` in `example_25.py` and print the sorted list of tools that ops engineers can run but viewers cannot. Then check which tools `viewer_tools` and `ops_tools` share with `&`.

---

## Run Commands

```bash
python3 module_05_collections_and_memory/lessons/lesson_25_sets_and_permissions/example_25.py
python3 module_05_collections_and_memory/lessons/lesson_25_sets_and_permissions/exercise_25.py
python3 module_05_collections_and_memory/lessons/lesson_25_sets_and_permissions/solution_25.py
```
