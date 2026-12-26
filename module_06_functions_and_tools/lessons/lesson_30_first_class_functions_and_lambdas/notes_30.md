# Lesson 30: First-Class Functions & `lambda`

**Lesson Goal:** Treat Python functions as values (without `()`), store them inside dictionaries to build a dynamic **Tool Registry**, pass functions as arguments, and write concise `lambda` helpers for `sorted(..., key=lambda ...)`.  
**Estimated Time:** 30 minutes  
**Prerequisites:** Lessons 27–29 (`def`, pure functions), Module 05 (dictionaries, `.get()`, lists of dicts)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **First-class function** | A function that can be stored in a variable, dict, or list just like a string or int. | Putting a contact card in your phone without dialing it yet. | `tool_fn = check_health` |
| **Reference vs Call** | `check_health` refers to the function object; `check_health("api")` runs it. | Holding a doorbell button vs pressing it. | `fn = check_health` *(no `()`)* |
| **Tool Registry** *(AI)* | A dictionary mapping tool name strings (`"check_health"`) to Python functions. | A switchboard mapping extension numbers to specialists. | `{"check_health": check_health}` |
| **Higher-order function** | A function that accepts another function as an argument. | A manager delegating work to whichever specialist you assign. | `run_with_audit(search_docs, "503")` |
| `lambda` | A compact, single-expression anonymous function. | A quick one-line sticky note instead of a full memo. | `lambda item: item["priority"]` |
| `key=` in `sorted()` | Tells `sorted()` which value to extract from each item when ranking. | Sorting folders by the date sticker on each tab. | `sorted(items, key=lambda x: x["p"])` |

---

## Part 1: Core Python — Step by Step

### 1.1 Functions without `()` are values
When you omit parentheses, Python does **not** run the function — it hands you the function object itself so you can store it and call it later:
```python
def ping(host):
    return f"pong:{host}"

fn = ping
print("name:", fn.__name__)
print("call:", fn("checkout"))
```
Output:
```text
name: ping
call: pong:checkout
```

### 1.2 Replacing giant `if/elif` chains with a dispatch dict
Instead of writing ten `if name == ... elif name == ...` branches, map string keys directly to functions:
```python
def add_one(x): return x + 1
def double(x): return x * 2

OPS = {"inc": add_one, "double": double}
chosen = OPS.get("double")
print(chosen(5))
```
Output:
```text
10
```
Adding a new tool takes **one line** in the dictionary instead of editing dispatch logic!

### 1.3 Passing functions as arguments
```python
def run_logged(tool_fn, arg):
    return f"[{tool_fn.__name__}] -> {tool_fn(arg)}"

def upper(text):
    return text.upper()

print(run_logged(upper, "alert"))
```
Output:
```text
[upper] -> ALERT
```

### 1.4 One-line `lambda` and `sorted(..., key=lambda ...)`
`lambda param: expression` creates a tiny function without naming it with `def`. It shines inside `sorted()`:
```python
tasks = [{"name": "docs", "p": 1}, {"name": "outage", "p": 3}, {"name": "bill", "p": 2}]
ordered = sorted(tasks, key=lambda t: t["p"], reverse=True)
print([t["name"] for t in ordered])
```
Output:
```text
['outage', 'bill', 'docs']
```
*(Note: Keep `lambda` short — if logic needs `if`/`elif` blocks or multiple lines, use a normal `def` with a docstring!)*

---

## Part 2: Agentic AI Connection

When an LLM chooses `"check_health"`, it outputs a **string**, not a Python call. A **Tool Registry** bridges that gap safely:
- **No unsafe code execution:** You only ever look up known keys in `TOOL_REGISTRY.get(tool_name)`.
- **Clean unknown-tool guard:** If the model hallucinates `"delete_db"`, `registry.get("delete_db")` returns `None`, so your agent returns a safe error observation instead of crashing!
- **Easy prioritization:** `sorted(tickets, key=lambda item: item["priority"], reverse=True)` lets your triage agent handle P3 outages before P1 cosmetic notes.

---

## Part 3: Line-by-Line Walkthrough of `example_30.py`

1. **Lines 5–17 (`check_health`, `lookup_billing`, `search_docs`):** Three simple single-argument tool functions returning formatted observation strings.
2. **Lines 21–24 (`selected_tool = check_health`):** Stores the function object *without* `()`, prints `.__name__`, then invokes `selected_tool("checkout")`.
3. **Lines 27–31 (`TOOL_REGISTRY`):** Maps string names (`"check_health"`, `"lookup_billing"`, `"search_docs"`) directly to the function objects.
4. **Lines 34–39 (`dispatch_tool`):** Uses `registry.get(tool_name)` — returns `"ERROR: Unknown tool ..."` if missing, otherwise calls `tool_fn(target)`.
5. **Lines 49–52 (`run_with_audit`):** Accepts any `tool_fn` as a parameter, invokes it, and wraps the output with `[AUDIT:<name>]`.
6. **Lines 59–69 (`tickets` + `sorted`):** Sorts three ticket dicts descending by `item["priority"]` using `key=lambda item: item["priority"], reverse=True`.

### Dispatch Trace

| Call | `registry.get(tool_name)` | Result |
| :--- | :--- | :--- |
| `dispatch_tool(TOOL_REGISTRY, "check_health", "checkout")` | `check_health` | `health(checkout): DEGRADED (503 spike)` |
| `dispatch_tool(TOOL_REGISTRY, "lookup_billing", "acct-99")` | `lookup_billing` | `billing(acct-99): 1 unpaid invoice` |
| `dispatch_tool(TOOL_REGISTRY, "delete_db", "prod")` | `None` | `ERROR: Unknown tool 'delete_db'` |

### Exact Output of `example_30.py`

```text
=== Functions as Values ===
Function object name: check_health
Calling via variable: health(checkout): DEGRADED (503 spike)

=== Dynamic Tool Dispatch ===
health(checkout): DEGRADED (503 spike)
billing(acct-99): 1 unpaid invoice
ERROR: Unknown tool 'delete_db'

=== Passing Functions as Arguments ===
[AUDIT:search_docs] docs(503): See Runbook RB-204

=== Ranked Tickets (lambda key) ===
P3 | T-2: 503 checkout outage
P2 | T-3: Invoice PDF missing
P1 | T-1: Update logo color
```

---

## Part 4: Common Errors & Fixes

### 1. Accidentally putting `()` when registering a function in a dict
```python
def f(x): return x
reg = {'f': f()}
```
Error (Python 3.12):
```text
TypeError: f() missing 1 required positional argument: 'x'
```
**Fix:** Drop the parentheses when storing the function: `reg = {'f': f}`.

### 2. Calling the result of `registry.get(name)` without checking for `None`
```python
fn = None
fn('checkout')
```
Error (Python 3.12):
```text
TypeError: 'NoneType' object is not callable
```
**Fix:** Always check `if tool_fn is None:` before calling `tool_fn(target)`.

### 3. Sorting a list of dicts without `key=`
```python
sorted([{'p': 2}, {'p': 1}])
```
Error (Python 3.12):
```text
TypeError: '<' not supported between instances of 'dict' and 'dict'
```
**Fix:** Tell Python which field to compare: `sorted(items, key=lambda d: d['p'])`.

### 4. Referencing a missing key inside `lambda`
```python
sorted([{'priority': 2}, {'score': 1}], key=lambda x: x['priority'])
```
Error (Python 3.12):
```text
KeyError: 'priority'
```
**Fix:** Use `.get("priority", 0)` when records might omit the field: `key=lambda x: x.get('priority', 0)`.

---

## Part 5: Quick Check Quiz

1. What is the difference between `TOOL_REGISTRY = {"ping": ping}` and `TOOL_REGISTRY = {"ping": ping()}`?
2. Why is a Tool Registry safer and cleaner than a giant `if/elif` chain?
3. What does `registry.get("delete_db")` return when `"delete_db"` is not registered?
4. When should you prefer `def` over `lambda`?
5. What argument makes `sorted(tickets, key=lambda t: t["priority"])` place priority `3` before priority `1`?

<details>
<summary><b>Click to reveal answers</b></summary>

1. Without `()`, the dict stores the function object to call later; with `()`, Python tries to call `ping()` immediately and stores its return value instead (or crashes if args are missing).
2. Adding new tools requires only a single dict entry, lookup is `O(1)`, and unknown tool names are rejected cleanly when `.get()` returns `None`.
3. `None`.
4. Whenever the function needs more than one simple expression, a docstring, or multiple `if`/`elif` steps.
5. `reverse=True`.

</details>

### Mini Extension Challenge
Add a fourth tool `check_latency(service)` to `TOOL_REGISTRY` in `example_30.py` and dispatch it through `dispatch_tool()` without modifying `dispatch_tool()` at all!

---

## Run Commands

```bash
python3 module_06_functions_and_tools/lessons/lesson_30_first_class_functions_and_lambdas/example_30.py
python3 module_06_functions_and_tools/lessons/lesson_30_first_class_functions_and_lambdas/exercise_30.py
python3 module_06_functions_and_tools/lessons/lesson_30_first_class_functions_and_lambdas/solution_30.py
```
