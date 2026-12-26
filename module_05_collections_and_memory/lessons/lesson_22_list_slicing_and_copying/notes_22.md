# Lesson 22: List Slicing, Copying & `.join()`

**Lesson Goal:** Extract sliding windows safely from conversation history, avoid the `-0:` and aliasing traps, and format lists cleanly with `.join()`.  
**Estimated Time:** 20–25 minutes  
**Prerequisites:** Modules 01–04 + Lesson 21 (lists, indexing, `.append()`, `len()`, `if`/`else`)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **Slice (`[start:stop]`)** | Extracts a new sub-list from `start` up to `stop - 1`. | Cutting out rows 2–4 from a printed table. | `msgs[1:4]` |
| **Tail slice (`[-N:]`)** | Takes the last `N` items from a list. | Reading only the 3 newest texts in a chat. | `msgs[-3:]` |
| **Chained slice** | Applying a second slice right after the first slice. | Skipping the cover page, then reading the last 3 pages. | `msgs[1:][-3:]` |
| **The `-0:` trap** | Because `-0 == 0`, `msgs[-0:]` returns the **entire** list! | Asking for "the last 0 messages" and getting all 1,000. | `if n > 0: msgs[-n:]` |
| **Alias (`b = a`)** | Two variable names pointing to the **exact same** list object. | Two house keys opening the same front door. | `alias = history` |
| **Shallow copy** | Creating a *separate* list with `.copy()` or `list(a)`. | Photocopying a document before marking it up. | `draft = history.copy()` |
| **`is` / `is not`** | Checks whether two names point to the exact same object in memory. | Checking if two keys open the same house. | `draft is not history` |
| `sep.join(items)` | Glues a list of strings together with `sep` between items. | Threading beads onto a string with spacers. | `" \| ".join(window)` |
| **Pinned prompt** *(AI)* | Keeping `history[0]` (system rules) even as old turns scroll off. | Sticking the rules card at the top of a whiteboard. | `[history[0]] + history[1:][-3:]` |

---

## Part 1: Core Python — Step by Step

### 1.1 Basic slicing (`[start:stop]`) and tail slices (`[-N:]`)
```python
msgs = ["sys", "u1", "a1", "u2", "a2"]
print(msgs[1:3])   # indexes 1 and 2
print(msgs[-2:])   # last 2 items
```
Output:
```text
['u1', 'a1']
['u2', 'a2']
```
Just like string slicing (Lesson 10) and `range()`, `stop` is always excluded. Omitting `stop` (`[-2:]`) runs all the way to the end.

### 1.2 Chained slices exclude the pinned header
```python
msgs = ["sys", "u1", "a1", "u2"]
print(msgs[1:][-2:])
```
Output:
```text
['a1', 'u2']
```
First `msgs[1:]` drops `"sys"`, giving `["u1", "a1", "u2"]`. Then `[-2:]` grabs only the last 2 turns — guaranteeing `"sys"` is never duplicated!

### 1.3 Aliasing (`b = a`) vs copying (`.copy()` / `list()`)
```python
a = ["sys", "u1"]
b = a              # alias! SAME list
c = a.copy()       # independent copy
b.append("u2")
print(a)
print(c)
```
Output:
```text
['sys', 'u1', 'u2']
['sys', 'u1']
```
Assigning `b = a` does **not** copy the list. Always use `.copy()` or `list(a)` before editing a scratch draft.

### 1.4 The `-0:` trap
```python
msgs = ["sys", "u1", "u2"]
n = 0
print(msgs[-n:])   # BUG: -0 is 0, so this returns ALL items!
```
Output:
```text
['sys', 'u1', 'u2']
```
When `n` can be `0`, always guard with `if n > 0: ... else: []`.

### 1.5 Formatting lists cleanly with `.join()`
```python
stages = ["open", "triaged", "resolved"]
print(" | ".join(stages))
```
Output:
```text
open | triaged | resolved
```
Every element passed to `.join()` must be a `str`.

---

## Part 2: Agentic AI Connection

LLMs have a finite **context window**. If an agent sends every message since day one, token costs explode and old noise distracts the model. The classic solution is a **sliding window with a pinned system prompt**:

```python
MAX_TURNS = 2
history = ["[SYS] Be safe", "u1: hi", "a1: hello", "u2: 503", "a2: checking"]
recent = history[1:][-MAX_TURNS:] if MAX_TURNS > 0 else []
window = [history[0]] + recent
print(" | ".join(window))
```
Output:
```text
[SYS] Be safe | u2: 503 | a2: checking
```
Notice why `[history[0]]` is wrapped in brackets: you can concatenate `list + list`, never `str + list`!

---

## Part 3: Line-by-Line Walkthrough of `example_22.py`

1. **History setup (Lines 4–12):** Sets `MAX_RECENT = 3` and defines a 6-item `history` list starting with `"[SYSTEM] Be concise and safe."` at index `0`.
2. **Aliasing vs copying (Lines 17–23):** Assigns `alias_view = history` (same object) and `safe_copy = history.copy()` (separate object). Appending to `safe_copy` leaves `len(history)` at `6`. Using `is` and `is not` confirms the difference.
3. **Demonstrating the `-0:` trap (Lines 27–28):** Sets `window_size = 0` and prints `len(history[-window_size:])`, which surprisingly prints `6` instead of `0`!
4. **Safe guarded window (Lines 31–35):** Uses `if window_size > 0:` to slice, otherwise sets `recent = []`.
5. **Pinned sliding window (Lines 38–40):** Builds `pinned_window = [history[0]] + history[1:][-MAX_RECENT:]` (4 messages total) and prints them joined by `" | "`.
6. **Second copy style (Lines 43–46):** Uses `list(history)` to create another independent copy, redacts index `1` on the clone, and proves `history[1]` is untouched.

### Slice Behavior Comparison Table

| Expression (`len(history) == 6`) | Result Length | Includes `[SYSTEM]`? | Safe when `n == 0`? |
| :--- | :---: | :---: | :---: |
| `history[-3:]` | `3` | No | No (`-0:` returns all 6!) |
| `history[1:][-3:]` | `3` | No | No (`-0:` returns all 5!) |
| `[history[0]] + history[1:][-3:]` | `4` | Yes (pinned once) | Only with `if n > 0:` guard |
| `history[-0:]` | `6` | Yes (whole list!) | **TRAP!** |

### Exact Output of `example_22.py`

```text
Full history length: 6 messages
Original length after safe_copy.append: 6
Alias still points to same list: True
Safe copy is a separate list   : True

TRAP history[-0:] length: 6
SAFE window (size 0)    : []

Pinned window (4 messages):
[SYSTEM] Be concise and safe. | user: Checkout returns 503 | assistant: Checking api-gateway status | user: Any update yet?

Original index 1 untouched: 'user: Hi'
Cloned index 1 changed    : 'user: [REDACTED]'
```

---

## Part 4: Common Errors & Fixes

### 1. Slicing with strings instead of integers -> `TypeError`
```python
items = ['a', 'b']
print(items['0':'1'])
```
Verbatim Python 3.12 error: `TypeError: slice indices must be integers or None or have an __index__ method`  
**Fix:** Use integer slice bounds: `items[0:1]`.

### 2. Joining a list containing non-strings -> `TypeError`
```python
' | '.join(['a', 2])
```
Verbatim Python 3.12 error: `TypeError: sequence item 1: expected str instance, int found`  
**Fix:** Convert numbers to strings first (e.g., `'2'` or `str(2)`).

### 3. Silent bug: the `-0:` trap (no error raised!)
```python
items = ['sys', 'u1', 'u2']
print(items[-0:])
```
Buggy output: `['sys', 'u1', 'u2']` (returns the whole list instead of `[]`!)  
**Fix:** Guard with `if n > 0: recent = items[-n:] else: recent = []`.

### 4. Silent bug: accidental aliasing (no error raised!)
```python
a = ['sys', 'u1']
b = a
b.append('u2')
print(a)
```
Buggy output: `['sys', 'u1', 'u2']` (`a` got mutated through `b`!)  
**Fix:** Use `b = a.copy()` or `b = list(a)` whenever you want an independent list.

---

## Part 5: Quick Check Quiz

1. Given `msgs = ["sys", "u1", "a1", "u2"]`, what does `msgs[1:][-1:]` return?
2. Why does `msgs[-n:]` fail silently when `n = 0`?
3. What is the difference between `b = a` and `b = a.copy()`?
4. Why do we write `[history[0]] + history[1:][-3:]` instead of `history[0] + history[1:][-3:]`?
5. What happens if you call `" | ".join(["ok", 200])`?

<details>
<summary><b>Click to reveal answers</b></summary>

1. `["u2"]` — `msgs[1:]` removes `"sys"`, and `[-1:]` returns a 1-element list with the last item.
2. In Python, `-0` equals `0`, so `msgs[-0:]` becomes `msgs[0:]`, which returns the **entire** list instead of `[]`.
3. `b = a` creates an **alias** pointing to the exact same list object. `b = a.copy()` creates a brand-new list so edits to `b` do not mutate `a`.
4. `history[0]` is a `str`, while `history[1:][-3:]` is a `list`. Wrapping `[history[0]]` makes both sides lists so `+` concatenates them cleanly.
5. `TypeError: sequence item 1: expected str instance, int found`.

</details>

### Mini Extension Challenge
Test `example_22.py` with `MAX_RECENT = 10` (larger than the 5 non-system messages). Verify that Python slicing never raises `IndexError` when the slice length exceeds the list length!

---

## Run Commands

```bash
python3 module_05_collections_and_memory/lessons/lesson_22_list_slicing_and_copying/example_22.py
python3 module_05_collections_and_memory/lessons/lesson_22_list_slicing_and_copying/exercise_22.py
python3 module_05_collections_and_memory/lessons/lesson_22_list_slicing_and_copying/solution_22.py
```
