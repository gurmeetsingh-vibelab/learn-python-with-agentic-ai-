# Lesson 24: Dictionaries Basics

**Lesson Goal:** Map meaningful keys to values with dictionaries (`{key: value}`), handle missing keys safely with `.get()`, update/delete entries, and loop with `.keys()`, `.values()`, and `.items()`.  
**Estimated Time:** 20–25 minutes  
**Prerequisites:** Modules 01–04 + Lessons 21–23 (lists, tuples, unpacking, `for` loops, f-strings)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **Dictionary (`{k: v}`)** | A mutable collection of `key: value` pairs for fast name-based lookup. | A phonebook: look up a name, get a number instantly. | `msg = {"role": "user"}` |
| **Key** | The unique lookup label (must be hashable, like `str`, `int`, `tuple`). | The tab label on a filing folder. | `"role"` |
| **Value** | The data stored under a key (can be any type). | The document inside that folder. | `"user"` |
| `KeyError` | Crash raised when looking up or deleting a missing key directly. | Searching a filing cabinet for a folder that doesn't exist. | `msg["missing"]` -> crash |
| `.get(key, default)` | Looks up `key`; returns `default` (or `None`) instead of crashing. | Asking reception: "If absent, say `unknown`." | `msg.get("region", "unknown")` |
| `del d[key]` | Deletes a key/value pair by key (crashes if missing). | Shredding a specific labeled folder. | `del msg["temp"]` |
| `.pop(key, default)` | Removes `key` and returns its value (safe if `default` is given). | Pulling a folder out of the drawer and holding it. | `m = msg.pop("model", "none")` |
| `.keys()` / `.values()` | Views of just the labels or just the stored data. | Reading only folder tabs, or only folder contents. | `d.keys()`, `d.values()` |
| `.items()` | View of `(key, value)` tuple pairs — great for unpacking in `for`. | Reading each tab together with its contents. | `for k, v in d.items():` |
| **Structured message** *(AI)* | An LLM chat turn formatted as `{"role": ..., "content": ...}`. | A standardized email envelope with `From:` and `Body:`. | `{"role": "user", "content": "Hi"}` |

---

## Part 1: Core Python — Step by Step

### 1.1 Creating a dict and looking up values
```python
msg = {"role": "user", "content": "Server 503"}
print(msg["role"])
print(msg.get("region", "unknown"))
```
Output:
```text
user
unknown
```
Use `msg["role"]` when a key is **guaranteed** to exist; use `.get(key, default)` whenever a key might be optional or missing.

### 1.2 Adding and updating keys
```python
owners = {"auth": "identity"}
owners["billing"] = "finops"     # add new key
owners["auth"] = "security"      # update existing key
print(owners)
```
Output:
```text
{'auth': 'security', 'billing': 'finops'}
```
The syntax is identical: if the key is new, Python adds it; if it already exists, Python overwrites its value.

### 1.3 Removing keys with `.pop()` and `del`
```python
msg = {"role": "user", "model": "gpt-mini", "temp": True}
model = msg.pop("model", "none")
del msg["temp"]
print(model, msg)
```
Output:
```text
gpt-mini {'role': 'user'}
```
Pass a default to `.pop(key, "none")` so deleting an optional key never crashes your script.

### 1.4 Looping with `.keys()`, `.values()`, and `.items()`
```python
status = {"api": "up", "db": "down"}
print(list(status.keys()))
print(list(status.values()))
for name, state in status.items():
    print(f"{name}: {state}")
```
Output:
```text
['api', 'db']
['up', 'down']
api: up
db: down
```
Notice how `.items()` returns `(key, value)` pairs — directly using the tuple unpacking you learned in Lesson 23!

---

## Part 2: Agentic AI Connection

Every major LLM API (OpenAI, Gemini, Anthropic) represents chat turns as **dictionaries** with keys like `"role"` and `"content"`. Agents also rely on flat dictionaries as **lookup tables** to route tickets to owning teams, check service status, or map customer IDs to tiers:

```python
service_owners = {"checkout": "payments-team", "auth": "identity-team"}
ticket_service = "legacy"
owner = service_owners.get(ticket_service, "unassigned")
print(f"Route '{ticket_service}' -> {owner}")
```
Output:
```text
Route 'legacy' -> unassigned
```
Safe `.get()` lookup ensures an unknown service routes cleanly to `"unassigned"` instead of crashing an agent with `KeyError`.

---

## Part 3: Line-by-Line Walkthrough of `example_24.py`

1. **Structured message dict (Lines 6–10):** Creates a flat `message` dict holding `"role"`, `"content"`, and `"priority"`.
2. **Direct vs `.get()` lookup (Lines 13–14):** Reads `message['role']` directly (`"user"`) and reads optional `'region'` safely with `.get('region', 'unknown')`.
3. **Add, update, pop, del (Lines 17–22):** Adds `"model"`, updates `"priority"` from `"high"` to `"critical"`, pops `"model"` into `removed_model`, adds `"temp_flag"`, and removes it with `del`.
4. **Iterating with `.items()` (Lines 25–27):** Unpacks `for key, value in message.items():` to print every remaining field in neat columns.
5. **Service owner lookup table (Lines 30–40):** Creates `service_owners`, adds `"billing"`, joins `.keys()` into a comma-separated list, tests both a hit (`'checkout'`) and a miss (`'legacy'`) via `.get()`, and counts values with `len(list(service_owners.values()))`.

### Dictionary Operation Trace (`message`)

| Step | Code | Keys Present | `priority` Value |
| :--- | :--- | :--- | :--- |
| Init | `message = {...}` | `role, content, priority` | `"high"` |
| Add | `message["model"] = "gpt-mini"` | `role, content, priority, model` | `"high"` |
| Update | `message["priority"] = "critical"` | `role, content, priority, model` | `"critical"` |
| Pop | `message.pop("model", "none")` | `role, content, priority` | `"critical"` |
| Add + Del | `temp_flag` added then deleted | `role, content, priority` | `"critical"` |

### Exact Output of `example_24.py`

```text
=== Structured Message Record ===
Role    : user
Region  : unknown
Popped key 'model': 'gpt-mini'

Message fields:
  role      : user
  content   : Checkout returns 503 on EU region
  priority  : critical

=== Service Owner Lookup Table ===
Known services: checkout, auth, search, billing
Owner of 'checkout': payments-team
Owner of 'legacy'  : unassigned
Total teams listed : 4
```

---

## Part 4: Common Errors & Fixes

### 1. Accessing a missing key directly -> `KeyError`
```python
d = {'role': 'user'}
print(d['content'])
```
Verbatim Python 3.12 error: `KeyError: 'content'`  
**Fix:** Use `d.get('content', '')` when the key might not exist, or check `if 'content' in d:`.

### 2. Using a list as a dictionary key -> `TypeError`
```python
d = {['a']: 1}
```
Verbatim Python 3.12 error: `TypeError: unhashable type: 'list'`  
**Fix:** Dictionary keys must be immutable/hashable (use a `str`, `int`, or `tuple` like `('a',)` instead of a `list`).

### 3. Popping a missing key without a default -> `KeyError`
```python
d = {'role': 'user'}
d.pop('missing')
```
Verbatim Python 3.12 error: `KeyError: 'missing'`  
**Fix:** Always pass a fallback default for optional keys: `d.pop('missing', None)`.

### 4. Deleting a missing key with `del` -> `KeyError`
```python
d = {'role': 'user'}
del d['missing']
```
Verbatim Python 3.12 error: `KeyError: 'missing'`  
**Fix:** Guard with `if 'missing' in d: del d['missing']`, or use `d.pop('missing', None)`.

---

## Part 5: Quick Check Quiz

1. When should you use `d.get("region", "unknown")` instead of `d["region"]`?
2. What happens if you assign `d["priority"] = "critical"` when `"priority"` is already in `d`?
3. Why can't you use a Python `list` as a dictionary key?
4. What does `for k, v in d.items():` unpack on each pass?
5. What is the safest one-line way to delete a key that might *not* exist?

<details>
<summary><b>Click to reveal answers</b></summary>

1. Whenever `"region"` is optional or might be missing — `.get()` returns `"unknown"` instead of raising `KeyError`.
2. Python updates (overwrites) the existing value for `"priority"` in place; it does not create a duplicate key.
3. Because lists are mutable and therefore unhashable — if a key could change, Python could no longer locate it reliably.
4. Each `(key, value)` tuple pair from the dictionary.
5. `d.pop(key, None)`.

</details>

### Mini Extension Challenge
Add a `"tier_sla"` dictionary in `example_24.py` mapping `"enterprise": "15m"`, `"pro": "1h"`, and `"starter": "24h"`. Print every tier and SLA using `.items()`, then look up `"free"` safely with default `"best-effort"`.

---

## Run Commands

```bash
python3 module_05_collections_and_memory/lessons/lesson_24_dictionaries_basics/example_24.py
python3 module_05_collections_and_memory/lessons/lesson_24_dictionaries_basics/exercise_24.py
python3 module_05_collections_and_memory/lessons/lesson_24_dictionaries_basics/solution_24.py
```
