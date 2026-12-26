# Lesson 21: Lists Basics

**Lesson Goal:** Store, inspect, update, and trim ordered collections of items using Python lists (`[]`) — the backbone of agent observation and message buffers.  
**Estimated Time:** 20–25 minutes  
**Prerequisites:** Modules 01–04 (`print()`, variables, strings, `len()`, indexing, `if`/`else`, `for` loops)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **List (`[]`)** | An ordered, changeable sequence of items. | A numbered clipboard where you can add or cross off lines. | `obs = ["ping", "ok"]` |
| **Mutable** | Can be changed *in place* after creation (unlike strings). | Writing on a whiteboard instead of carving in stone. | `obs[0] = "pong"` |
| **Index (`[i]`)** | Position of an item, starting at `0` (or `-1` from the end). | Seat numbers on a bus, counting from row 0. | `obs[-1]` |
| `.append(x)` | Adds one item `x` to the *end* of the list. | Clipping a new sticky note to the bottom of a list. | `obs.append("retry")` |
| `.extend(items)` | Adds every item from another list to the *end*. | Stapling a second page of notes onto the first. | `obs.extend(["a", "b"])` |
| `.insert(i, x)` | Inserts `x` at position `i`, shifting later items right. | Slipping an urgent memo to the top of an inbox stack. | `obs.insert(0, "URGENT")` |
| `.pop()` | Removes and returns the *last* item (or item at index `i`). | Taking the top plate off a stack to inspect it. | `last = obs.pop()` |
| `.remove(x)` | Removes the *first* matching value `x` from the list. | Crossing out the first occurrence of `"noise"`. | `obs.remove("noise")` |
| `len(items)` | Counts how many items are currently in the list. | Counting cards in your hand. | `len(obs)` |
| `if not items:` | Truthy check that is `True` when a list is empty (`[]`). | Checking if the inbox tray has zero papers left. | `if not obs: print("empty")` |

---

## Part 1: Core Python — Step by Step

### 1.1 Creating a list and checking if it is empty
```python
notes = []
if not notes:
    print("Empty buffer!")
```
Output:
```text
Empty buffer!
```
An empty list `[]` is falsy (from Lesson 12), so `if not notes:` is the cleanest Pythonic way to check whether a list has zero items.

### 1.2 Adding items: `.append()`, `.extend()`, and `.insert()`
```python
steps = ["read"]
steps.append("check")
steps.extend(["retry", "done"])
steps.insert(0, "start")
print(steps)
```
Output:
```text
['start', 'read', 'check', 'retry', 'done']
```
Notice the difference: `.append(x)` adds **one** item; `.extend([...])` unpacks multiple items from another list; `.insert(i, x)` places an item at a chosen index.

### 1.3 Indexing and updating items in place
```python
steps = ["start", "read", "retry"]
print(steps[0], steps[-1])
steps[2] = "resolved"
print(steps)
```
Output:
```text
start retry
['start', 'read', 'resolved']
```
Unlike strings (which raise `TypeError` when you try to edit one character), lists are **mutable** — you can overwrite any valid slot directly.

### 1.4 Removing items: `.remove()` and `.pop()`
```python
notes = ["ping", "noise", "retry", "temp"]
notes.remove("noise")
last = notes.pop()
print(f"removed={last!r} | remaining={notes}")
```
Output:
```text
removed='temp' | remaining=['ping', 'retry']
```
Use `.remove(value)` when you know *what* to delete, and `.pop()` when you want to remove *by position* (and keep the removed item).

### 1.5 Looping and counting with `len()`
```python
alerts = ["503 api", "timeout db"]
print(f"Count: {len(alerts)}")
for alert in alerts:
    print(f"- {alert}")
```
Output:
```text
Count: 2
- 503 api
- timeout db
```

---

## Part 2: Agentic AI Connection

In Modules 01–04, our scripts had to glue log lines into one giant string (`session_trace += ...`). That works for printing, but an AI agent needs a **structured buffer** where it can:

1. **Append new observations** after each tool call (`observations.append(...)`).
2. **Pin a system message at index `0`** (`observations.insert(0, "[SYSTEM] ...")`).
3. **Update the latest status** without rebuilding the whole transcript (`observations[2] = ...`).
4. **Drop noise or pop the last draft** before sending messages to an LLM.

```python
messages = []
messages.append("user: Checkout returns 503")
messages.append("assistant: Checking health...")
messages.insert(0, "system: Be concise.")
print(f"{len(messages)} messages ready -> latest: {messages[-1]}")
```
Output:
```text
3 messages ready -> latest: assistant: Checking health...
```

---

## Part 3: Line-by-Line Walkthrough of `example_21.py`

1. **Initialization (Lines 4–10):** Sets `AGENT_NAME = "MemoryBuffer"`, creates `observations = []`, and uses `if not observations:` to confirm the buffer starts empty.
2. **Appending observations (Lines 13–15):** Adds three events in chronological order with `.append()`.
3. **Extending with a batch (Lines 18–19):** Appends both items from `extra_notes` at once using `.extend()`. Now there are 5 items.
4. **Reading & updating (Lines 22–24):** Prints index `0` and index `-1`, then replaces index `2` (`"Retry scheduled"`) with `"Retry succeeded (200 OK)"`.
5. **Inserting at the front (Line 27):** Uses `.insert(0, "[SYSTEM] Triage agent initialized")` to push the system header to index `0` and shift every earlier item right by 1.
6. **Removing & popping (Lines 30–32):** Removes `"Cache hit rate dropped"` by value with `.remove()`, then pops the final item (`"Escalation rule matched"`) with `.pop()` and prints it.
7. **Summary loop (Lines 35–37):** Prints `len(observations)` (`4`) and iterates over each active note.

### State Trace Table (`observations`)

| After Step | Operation | `len` | Contents Summary |
| :--- | :--- | :---: | :--- |
| Init | `observations = []` | `0` | Empty list |
| `.append()` x3 | Added ticket, health check, retry | `3` | `[ticket, health, retry]` |
| `.extend()` | Added cache note + escalation note | `5` | `[ticket, health, retry, cache, escalation]` |
| Update `[2]` | Overwrote retry status | `5` | `[ticket, health, retry_ok, cache, escalation]` |
| `.insert(0, ...)` | Added `[SYSTEM]` at index `0` | `6` | `[SYS, ticket, health, retry_ok, cache, escalation]` |
| `.remove(...)` | Deleted cache note | `5` | `[SYS, ticket, health, retry_ok, escalation]` |
| `.pop()` | Removed & returned escalation note | `4` | `[SYS, ticket, health, retry_ok]` |

### Exact Output of `example_21.py`

```text
=== MemoryBuffer: Observation & Message Log ===
Observation buffer is empty. Starting fresh run.

First observation: Ticket received: 503 outage
Latest observation: Escalation rule matched
Popped note: 'Escalation rule matched'

Active observations (4 items):
  - [SYSTEM] Triage agent initialized
  - Ticket received: 503 outage
  - Health check: api-gateway timeout
  - Retry succeeded (200 OK)
```

---

## Part 4: Common Errors & Fixes

### 1. Accessing an index that doesn't exist -> `IndexError`
```python
items = ['a', 'b']
print(items[2])
```
Verbatim Python 3.12 error: `IndexError: list index out of range`  
**Fix:** Remember valid indexes for length `n` are `0` through `n - 1` (or `-n` through `-1`). Check `if len(items) > 2:` first.

### 2. Removing a value that isn't present -> `ValueError`
```python
items = ['a', 'b']
items.remove('z')
```
Verbatim Python 3.12 error: `ValueError: list.remove(x): x not in list`  
**Fix:** Guard with `if 'z' in items:` before calling `.remove('z')`.

### 3. Popping from an empty list -> `IndexError`
```python
items = []
items.pop()
```
Verbatim Python 3.12 error: `IndexError: pop from empty list`  
**Fix:** Guard with `if items:` before calling `.pop()`.

### 4. Reassigning the result of `.append()` (the `None` trap!)
```python
items = ['a']
items = items.append('b')
print(items)
```
Buggy output: `None`  
**Fix:** `.append()` mutates the list *in place* and returns `None`. Call `items.append('b')` on its own line — never assign it back to `items`!

### 5. Calling `.add()` on a list -> `AttributeError`
```python
items = ['a']
items.add('b')
```
Verbatim Python 3.12 error: `AttributeError: 'list' object has no attribute 'add'`  
**Fix:** Lists use `.append()` (`.add()` belongs to sets, which you will meet in Lesson 25).

---

## Part 5: Quick Check Quiz

1. What is the difference between `items.append(["x", "y"])` and `items.extend(["x", "y"])`?
2. Why does `items = items.append("ok")` destroy your list?
3. If `msgs = ["sys", "u1", "a1"]`, what does `msgs.insert(1, "alert")` produce?
4. When should you prefer `.pop()` over `.remove()`?
5. What does `if not items:` check?

<details>
<summary><b>Click to reveal answers</b></summary>

1. `.append(["x", "y"])` adds **one** nested list as a single element; `.extend(["x", "y"])` adds `"x"` and `"y"` as two separate elements.
2. Because `.append()` changes the list in place and returns `None`, so reassigning replaces your list with `None`.
3. `["sys", "alert", "u1", "a1"]` — `"alert"` goes at index `1` and existing items shift right.
4. Use `.pop()` when removing by position (usually the last item) or when you need the removed value returned. Use `.remove()` when deleting by value.
5. Whether `items` is empty (`len(items) == 0`).

</details>

### Mini Extension Challenge
Add a guard in `example_21.py` that checks `if "Escalation rule matched" in observations:` before calling `.remove()` or `.pop()`, and print how many characters total appear across all remaining observations using a `for` loop accumulator.

---

## Run Commands

```bash
python3 module_05_collections_and_memory/lessons/lesson_21_lists_basics/example_21.py
python3 module_05_collections_and_memory/lessons/lesson_21_lists_basics/exercise_21.py
python3 module_05_collections_and_memory/lessons/lesson_21_lists_basics/solution_21.py
```
