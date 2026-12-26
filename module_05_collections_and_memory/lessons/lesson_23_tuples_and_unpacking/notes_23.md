# Lesson 23: Tuples & Unpacking

**Lesson Goal:** Store tamper-proof fixed records with immutable tuples (`()`), unpack values cleanly in assignments and `for` loops, and number items with `enumerate()`.  
**Estimated Time:** 20–25 minutes  
**Prerequisites:** Modules 01–04 + Lessons 21–22 (lists, `.append()`, `for` loops, f-strings)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **Tuple (`()`)** | An ordered, **immutable** (read-only) sequence of items. | A laminated receipt — you can read it, not rewrite it. | `rec = (1, "ping", "ok")` |
| **Immutable** | Cannot be changed after creation (no item assignment, no `.append()`). | Printed ink on paper instead of pencil. | `rec[2]` works; `rec[2] = "x"` errors |
| **1-item tuple `(x,)`** | A single-value tuple — the trailing comma is required! | A 1-item packing list still sealed in a box. | `flag = ("pinned",)` |
| **Unpacking** | Splitting a tuple's values into separate variables in one line. | Taking a fork, knife, and spoon out of one napkin roll. | `step, tool, res = rec` |
| **Loop unpacking** | Unpacking each tuple directly inside a `for` loop header. | Opening one labeled envelope at a time in a stack. | `for s, t, r in log:` |
| `enumerate(seq, start=1)` | Pairs every item with its index number automatically. | Stamping row numbers `1, 2, 3...` on a checklist. | `for i, x in enumerate(log, start=1):` |
| **Audit log** *(AI)* | An append-only list of immutable `(step, tool, outcome)` events. | A flight data recorder storing fixed snapshots. | `audit.append((1, "read", "ok"))` |

---

## Part 1: Core Python — Step by Step

### 1.1 Creating tuples and accessing by index
```python
record = (1, "check_api", "ok")
print(record[0], record[1], record[-1])
```
Output:
```text
1 check_api ok
```
Tuples support indexing, slicing, and `len()` just like lists — the big difference is you **cannot modify** them after creation.

### 1.2 The 1-item tuple comma rule
```python
real_tuple = ("critical",)
just_a_string = ("critical")
print(type(real_tuple).__name__, type(just_a_string).__name__)
```
Output:
```text
tuple str
```
Parentheses alone just group expressions (like `(2 + 3) * 4`). The **comma** is what actually builds a tuple!

### 1.3 Unpacking in assignment
```python
entry = (2, "lookup_kb", "found")
step, tool, outcome = entry
print(f"Step {step}: {tool} -> {outcome}")
```
Output:
```text
Step 2: lookup_kb -> found
```
The number of variable names on the left must match the exact number of items in the tuple on the right.

### 1.4 Unpacking inside a `for` loop
```python
events = [(1, "read", "ok"), (2, "ping", "timeout")]
for step, tool, outcome in events:
    print(f"{step}. {tool}: {outcome}")
```
Output:
```text
1. read: ok
2. ping: timeout
```

### 1.5 Automatic numbering with `enumerate()`
```python
tools = ["read_ticket", "check_db"]
for num, name in enumerate(tools, start=1):
    print(f"#{num}: {name}")
```
Output:
```text
#1: read_ticket
#2: check_db
```
By default, `enumerate(tools)` starts at `0`; pass `start=1` for human-friendly row numbers.

---

## Part 2: Agentic AI Connection

When an agent takes real actions (reading tickets, calling APIs, paging on-call), security teams need an **audit trail** that cannot be accidentally rewritten by later steps:

- Use a **list** (`audit_log = []`) for the *sequence*, because new steps keep arriving.
- Use a **tuple** (`(step, tool, outcome)`) for each *record*, because a completed step is a fixed historical fact.

```python
audit_log = []
audit_log.append((1, "read_ticket", "ok"))
audit_log.append((2, "check_health", "503"))
for step, tool, outcome in audit_log:
    print(f"[AUDIT #{step}] {tool} -> {outcome}")
```
Output:
```text
[AUDIT #1] read_ticket -> ok
[AUDIT #2] check_health -> 503
```
If any later line accidentally tries `audit_log[0][2] = "fake"`, Python immediately stops it with a `TypeError`.

---

## Part 3: Line-by-Line Walkthrough of `example_23.py`

1. **1-item tuple proof (Lines 8–11):** Compares `("critical",)` (`tuple`) against `("critical")` (`str`) using `type(...).__name__`.
2. **Audit log setup (Lines 14–19):** Creates `audit_log` with three `(step, tool, outcome)` tuples and appends a fourth tuple `(4, "notify_oncall", "sent")`.
3. **Single-record unpacking (Lines 22–24):** Pulls `audit_log[0]` into `first_step`, `first_tool`, and `first_outcome`.
4. **Loop unpacking & counter (Lines 27–32):** Unpacks every entry directly in `for step, tool, outcome in audit_log:`, prints aligned columns with `{tool:<15}`, and increments `ok_count` when `outcome == "ok"`.
5. **`enumerate()` review (Lines 35–39):** Loops with `enumerate(audit_log, start=1)` to pair each entry with a 1-based `row_num`, then unpacks `entry` into its three fields.
6. **Summary line (Line 41):** Prints total entries (`4`) and OK outcomes (`2`).

### Tuple vs List Quick Comparison

| Property | List (`[...]`) | Tuple (`(...)`) |
| :--- | :--- | :--- |
| Mutable (can edit/append)? | Yes | No |
| Good for | Growing buffers, queues | Fixed records, audit entries |
| 1-item syntax | `["x"]` | `("x",)` *(comma required!)* |
| Supports unpacking & `enumerate()`? | Yes | Yes |

### Exact Output of `example_23.py`

```text
=== AuditLogBot: Immutable Action Audit Log ===
type(('critical',)) = tuple
type(('critical'))  = str

First record unpacked -> step=1, tool=read_ticket, outcome=ok

Audit trail:
  Step 1 | tool=read_ticket     | outcome=ok
  Step 2 | tool=check_health    | outcome=503_detected
  Step 3 | tool=lookup_runbook  | outcome=ok
  Step 4 | tool=notify_oncall   | outcome=sent

Indexed review with enumerate(..., start=1):
  Row #1: (1, read_ticket, ok)
  Row #2: (2, check_health, 503_detected)
  Row #3: (3, lookup_runbook, ok)
  Row #4: (4, notify_oncall, sent)

Total entries: 4 | OK outcomes: 2
```

---

## Part 4: Common Errors & Fixes

### 1. Trying to overwrite a tuple slot -> `TypeError`
```python
entry = (1, 'lookup', 'ok')
entry[2] = 'fail'
```
Verbatim Python 3.12 error: `TypeError: 'tuple' object does not support item assignment`  
**Fix:** Tuples are read-only by design. If you truly need a changed version, create a new tuple: `entry = (entry[0], entry[1], 'fail')`.

### 2. Forgetting the trailing comma in a 1-item tuple (silent trap!)
```python
x = ('lookup')
print(type(x))
```
Buggy output: `<class 'str'>` (it's just a string, NOT a tuple!)  
**Fix:** Add the trailing comma: `x = ('lookup',)`.

### 3. Unpacking too many values -> `ValueError`
```python
a, b = (1, 2, 3)
```
Verbatim Python 3.12 error: `ValueError: too many values to unpack (expected 2)`  
**Fix:** Match the exact count of names on the left: `a, b, c = (1, 2, 3)`.

### 4. Unpacking too few values -> `ValueError`
```python
a, b, c = (1, 2)
```
Verbatim Python 3.12 error: `ValueError: not enough values to unpack (expected 3, got 2)`  
**Fix:** Provide the matching number of variables (`a, b = (1, 2)`).

### 5. Calling `.append()` on a tuple -> `AttributeError`
```python
entry = (1, 'ok')
entry.append('x')
```
Verbatim Python 3.12 error: `AttributeError: 'tuple' object has no attribute 'append'`  
**Fix:** Store tuples *inside* a list (`log = []`) and call `log.append((1, 'ok'))`.

---

## Part 5: Quick Check Quiz

1. Why does `type(("only_one"))` return `str` instead of `tuple`?
2. Which is better for a growing list of audit events: a tuple of lists, or a list of tuples?
3. What does `enumerate(["a", "b"], start=1)` yield on each iteration?
4. What happens if you run `step, tool = (1, "ping", "ok")`?
5. Why is tuple immutability helpful for AI agent audit logs?

<details>
<summary><b>Click to reveal answers</b></summary>

1. Without a trailing comma, parentheses only group the expression `"only_one"`. Write `("only_one",)` to make a 1-item tuple.
2. A **list of tuples** — the outer list can grow with `.append()`, while each inner record stays tamper-proof.
3. `(1, "a")`, then `(2, "b")`.
4. `ValueError: too many values to unpack (expected 2)`.
5. Once an action record is created, no later bug can accidentally overwrite its `step`, `tool`, or `outcome` in place.

</details>

### Mini Extension Challenge
Add a fifth tuple `(5, "close_ticket", "ok")` to `audit_log` in `example_23.py`, and use `enumerate(audit_log, start=1)` to also print which row numbers had `outcome != "ok"`.

---

## Run Commands

```bash
python3 module_05_collections_and_memory/lessons/lesson_23_tuples_and_unpacking/example_23.py
python3 module_05_collections_and_memory/lessons/lesson_23_tuples_and_unpacking/exercise_23.py
python3 module_05_collections_and_memory/lessons/lesson_23_tuples_and_unpacking/solution_23.py
```
