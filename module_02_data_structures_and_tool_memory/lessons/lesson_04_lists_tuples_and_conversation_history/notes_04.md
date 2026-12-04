# Lesson 04: Lists, Tuples & Sliding Conversation History

---

## Glossary: Key Terms Used in This Lesson

Before reading code, let's define every term you will see in plain English:

| Term | Plain-English Meaning |
| :--- | :--- |
| **Sequence** | An ordered collection of items where position matters (`0`, `1`, `2`, ...). Both `list` and `tuple` are sequences. |
| **Mutable** | Can be changed after creation (you can add, edit, or remove items). `list` is mutable. |
| **Immutable** | Locked after creation (you cannot add, edit, or remove items). `tuple` and `str` are immutable. |
| **Index** | The position number of one item inside a sequence. Python starts counting at **`0`**, not `1`. |
| **Slice** | A sub-section copied out of a sequence using `[start:stop]`. |
| **Concatenation (`+`)** | Joining two sequences of the same type end-to-end (`[1, 2] + [3]` -> `[1, 2, 3]`). |
| **Unpacking** | Splitting a tuple or list directly into separate variables (`a, b = (10, 20)`). |
| **Stateless LLM** | An AI model that forgets everything after each request—your code must resend past messages every time. |
| **Context Window** | The maximum amount of text (messages/tokens) an LLM can read in one request. |
| **System Prompt** | Permanent top-level rules telling the AI agent who it is and what it must never do. |
| **Sliding Window** | Keeping only the newest `N` messages as a conversation grows, while dropping older ones. |
| **Audit Log** | A permanent step-by-step record of every action an agent took (used for debugging and security). |

---

## Part 1: Core Python — Every Concept & Syntax Used in Lesson 04

### 1.1 Lists (`list`) — Ordered, Changeable Collections
When one variable isn't enough—for example, you want to store 5 tasks or 10 chat messages—put them inside square brackets **`[ ]`**, separated by commas:

```python
tasks = ["read_notes", "run_example"]
print(tasks)         # ['read_notes', 'run_example']
print(len(tasks))    # 2  (`len()` counts how many items are inside)
```

**Modifying a list in place:**
- `.append(item)` adds one item to the **end** of the list:
  ```python
  tasks.append("solve_exercise")
  # tasks is now ['read_notes', 'run_example', 'solve_exercise']
  ```
- `tasks[0] = "read_notes_v2"` replaces the item at position `0`.
- `.pop()` removes and returns the last item.

### 1.2 Truthiness: What Does `if not messages:` Mean?
In Python, an **empty** list `[]` behaves like `False`, while a **non-empty** list `["hi"]` behaves like `True`.
So:
```python
if not messages:
    return []
```
is the clean Python shortcut for: *"If `messages` has 0 items (`len(messages) == 0`), return an empty list `[]` immediately."*

### 1.3 Indexing: Zero-Based (`0`) & Negative (`-1`)
Every item in a list has **two** position numbers: a positive index from the left, and a negative index from the right:

```text
Value:           ["sys",  "u1",  "a1",  "u2",  "a2"]
Positive index:     0      1      2      3      4
Negative index:    -5     -4     -3     -2     -1
```

- `msgs[0]` -> `"sys"` (always the **first** item)
- `msgs[1]` -> `"u1"` (the **second** item)
- `msgs[-1]` -> `"a2"` (always the **last** item, no matter how long the list is!)
- `msgs[-2]` -> `"u2"` (second from the end)

> **Warning:** Asking for an index that doesn't exist (like `msgs[99]` or `[][0]`) crashes with `IndexError`. That is why functions check `if not messages:` before reading `messages[0]`!

### 1.4 Slicing (`items[start:stop]`) & Chained Slicing
Slicing extracts a **new sublist** without changing the original list:

| Syntax | Meaning | Example on `["sys", "u1", "a1", "u2", "a2"]` |
| :--- | :--- | :--- |
| `msgs[1:4]` | Start at index `1`, stop **before** index `4` | `["u1", "a1", "u2"]` |
| `msgs[1:]` | From index `1` all the way to the end | `["u1", "a1", "u2", "a2"]` |
| `msgs[-2:]` | Start 2 items from the end, go to the end | `["u2", "a2"]` |
| `msgs[:3]` | From the beginning, stop before index `3` | `["sys", "u1", "a1"]` |

**Two super important slicing rules used in `example_04.py` and `exercise_04.py`:**
1. **Slicing never crashes if the list is shorter than you asked for:**
   `["u1", "a1"][-10:]` safely returns `["u1", "a1"]`!
2. **Chained slicing (`messages[1:][-2:]`):**
   Python reads left-to-right:
   - First, `messages[1:]` creates `["u1", "a1", "u2", "a2"]` (drops `"sys"` at index `0`).
   - Next, `[-2:]` slices the last 2 items of *that* sublist -> `["u2", "a2"]`.
3. **The `-0:` trap (`items[-0:]`):**
   Because `-0` equals `0`, `items[-0:]` is the exact same as `items[0:]`—it returns **every single item**, NOT an empty list! That is why we always check `if max_recent_turns <= 0:` first.

### 1.5 Wrapping a Single Item in `[ ]` & List Concatenation (`+`)
Look at this line from `example_04.py`:
```python
return [system_message] + conversation[-max_recent_turns:]
```
Why do we write **`[system_message]`** with square brackets instead of just `system_message`?
- `system_message` is a **`str`** (for example, `"sys"`).
- `conversation[-max_recent_turns:]` is a **`list`** (for example, `["u2", "a2"]`).
- In Python, `"sys" + ["u2", "a2"]` crashes with `TypeError` because you cannot add a `str` directly to a `list`!
- Wrapping it as `[system_message]` turns `"sys"` into a 1-item list `["sys"]`. Now `list + list` works cleanly:
  `["sys"] + ["u2", "a2"]` -> `["sys", "u2", "a2"]`.

### 1.6 Copying vs. Shared References (Why Slicing/Concatenation Is Safe)
Assigning `b = a` makes `b` point to the **exact same** list in memory:
```python
a = [1, 2]
b = a
b.append(3)   # Changes BOTH `b` and `a` -> a is now [1, 2, 3]!

c = list(a)   # Makes a brand-new copy (`a.copy()` or `a[:]` also work)
c.append(4)   # Changes ONLY `c`; `a` stays [1, 2, 3]
```

### 1.7 Tuples (`tuple`) — Immutable Records & Unpacking
A `tuple` uses parentheses **`( )`** instead of `[ ]`. Once created, it **cannot** be edited:
```python
record = ("Asha", 100)
# record[1] = 99  --> TypeError: 'tuple' object does not support item assignment
```
- **Tuple Unpacking:** Assign each position into its own named variable in one line:
  ```python
  student, score = record    # student = "Asha", score = 100
  ```
- **Tuple Unpacking Inside a `for` Loop:** When you have a list of 3-item tuples, unpack all 3 pieces directly in the `for` header:
  ```python
  audit_log = [
      (1, "check_auth", "healthy"),
      (2, "check_billing", "degraded"),
  ]
  for step, action, outcome in audit_log:
      print(f"Step {step}: {action} -> {outcome}")
  ```
- **Single-item tuple syntax:** `(42)` is just the number `42`; a 1-item tuple needs a trailing comma: `(42,)`.

### 1.8 Reading Type Hints & Special Syntax in Lesson 04 Files
You will see these annotations in `example_04.py` and `exercise_04.py`:
- `messages: list[str]` -> "`messages` is expected to be a `list` containing `str` items."
- `audit_log: list[tuple[int, str, bool]]` -> "a `list` where every item is a 3-part `tuple` of `(int, str, bool)`."
- `def record_audit_event(...) -> None:` -> "`-> None` means this function does NOT `return` a value; instead, it updates `audit_log` directly in place."
- `isinstance(log[0], tuple)` -> checks at runtime whether `log[0]` really is a `tuple` (`True` or `False`).
- `assert <condition>` -> used in `exercise_04.py` to test your code; if `<condition>` is `False`, Python stops with `AssertionError`.
- `if __name__ == "__main__":` -> tells Python: *"Run `main()` (or `run_checks()`) ONLY when this file is executed directly (`python example_04.py`), NOT if another file imports functions from it."*

---

## Part 2: Agentic AI Concepts Explained Simply

### 2.1 Why AI Models Are "Stateless"
When you chat with an LLM (like Gemini, GPT, or Claude), the model does **not** store your conversation inside its brain between requests. Every single API call is fresh—meaning **your Python code** must hold the conversation in a `list` and send the relevant history back on every turn!

### 2.2 The 4 Message Roles in an Agent Conversation
Every turn in an agent's history has a clear role:
1. **`system`:** Top-level rules (*"You are an Ops Agent. Never expose secrets."*). Must **never** be dropped!
2. **`user`:** What the human asked (*"Now check billing service"*).
3. **`tool`:** The raw observation returned by a Python tool function (*"billing-api=degraded"*).
4. **`assistant`:** The AI's response or reasoning (*"Auth service is healthy."*).

### 2.3 Why Agents Need a Sliding Context Window
Suppose a long debugging session reaches 200 messages:
- LLMs have a maximum **context window** (if you exceed it, the API rejects your request).
- Even before hitting the hard limit, sending 200 old messages on every turn wastes money and distracts the model!

**The Sliding-Window Solution:**
Keep `history[0]` (**system prompt pinned permanently**) + only the newest `N` messages from `history[1:]`:
```text
Full history:   [system] + [old_1, old_2, old_3, recent_1, recent_2, recent_3]
                                  (dropped)            (kept!)
Trimmed window: [system] + [recent_1, recent_2, recent_3]
```

### 2.4 Why Audit Logs Use Tuples Instead of Lists
When an agent takes actions in production, compliance and debugging teams inspect the **audit log** to answer: *"In what order did the agent call tools, and did each call succeed?"*
Storing each entry as `(step_number, tool_name, success)`—an immutable `tuple`—prevents later code from accidentally mutating a historical record.

---

## Part 3: Line-by-Line Walkthrough of `example_04.py`

Open [example_04.py](example_04.py) and trace both sections:

1. **Function `apply_sliding_window(messages, max_recent_turns)` (Lines 8–16):**
   - `if not messages: return []` -> handles an empty history safely.
   - `system_message = messages[0]` -> grabs the system instructions at index `0`.
   - `conversation = messages[1:]` -> grabs everything *after* index `0`.
   - `if max_recent_turns <= 0: return [system_message]` -> protects against the `-0:` slicing trap!
   - `return [system_message] + conversation[-max_recent_turns:]` -> joins the pinned 1-item list with the last `max_recent_turns` turns.

2. **Part A (`Simple List & Tuple Basics`, Lines 23–34):**
   - Builds `tasks = ["read_notes", "run_example"]`, appends `"solve_exercise"`, prints index `0`, index `-1`, and slice `[-2:]`.
   - Creates `record = ("Asha", 100)` and unpacks it into `student` and `score`.

3. **Part B (`Agent Context Window & Audit Log`, Lines 39–63):**
   - `history` has 6 strings: 1 `system:` message + 5 conversation turns.
   - `apply_sliding_window(history, max_recent_turns=3)` keeps `"system: ..."` plus the last 3 turns (`"assistant: Auth..."`, `"user: Now check..."`, `"tool: billing-api=degraded"`), dropping the 2 oldest turns.
   - Loops over `audit_log` unpacking `(step, action, outcome)` on every line.

---

## Part 4: Step-by-Step Guide for `exercise_04.py`

Open [exercise_04.py](exercise_04.py). You will replace `raise NotImplementedError(...)` inside two functions:

### Task 1: `trim_history(messages: list[str], max_total_messages: int) -> list[str]`
Carefully compare this with `example_04.py`:
- In `example_04.py`, the limit counted only *recent turns* (excluding system).
- Here, **`max_total_messages`** counts the **entire returned list** (including `messages[0]`)!
- Trace an example: `msgs = ["sys", "u1", "a1", "u2", "a2"]`, `max_total_messages = 3`:
  1. `not msgs` is `False`; `max_total_messages <= 0` is `False`; `max_total_messages == 1` is `False`.
  2. Since `"sys"` uses `1` slot, how many recent turns fit? `keep_recent = max_total_messages - 1` -> `3 - 1 = 2`.
  3. `msgs[1:]` is `["u1", "a1", "u2", "a2"]`; `[-2:]` is `["u2", "a2"]`.
  4. `[msgs[0]] + ["u2", "a2"]` -> `["sys", "u2", "a2"]` (total length = `3`!).
- Trace edge cases:
  - `trim_history(msgs, 1)` -> `max_total_messages == 1` -> `[msgs[0]]` -> `["sys"]`.
  - `trim_history([], 3)` -> `not messages` is `True` -> `[]`.

### Task 2: `record_audit_event(audit_log: list[tuple[int, str, bool]], tool_name: str, success: bool) -> None`
- Notice `-> None`: do **not** `return` anything; mutate `audit_log` in place using `.append(...)`!
- Trace two calls starting from `log = []`:
  1. First call `record_audit_event(log, "search_docs", True)`:
     `len(log)` is `0`, so `next_step = 0 + 1 = 1`. Appends `(1, "search_docs", True)`.
  2. Second call `record_audit_event(log, "run_sql", False)`:
     `len(log)` is now `1`, so `next_step = 1 + 1 = 2`. Appends `(2, "run_sql", False)`.

Run both files:
```bash
python module_02_data_structures_and_tool_memory/lessons/lesson_04_lists_tuples_and_conversation_history/example_04.py
python module_02_data_structures_and_tool_memory/lessons/lesson_04_lists_tuples_and_conversation_history/exercise_04.py
```

---

## Common Pitfalls

1. **Forgetting `[ ]` around `messages[0]` when concatenating:** `messages[0] + messages[-2:]` raises `TypeError` because you cannot `+` a `str` and a `list`. Always write `[messages[0]] + ...`.
2. **The `-0:` slicing trap:** `items[-0:]` is identical to `items[0:]` (returns everything!). Always guard `<= 0` before negating.
3. **Dropping `history[0]`:** Never slice `history[-N:]` without keeping `history[0]` pinned.
4. **Using `return` inside `record_audit_event` instead of `.append()`:** Callers pass `log` expecting `log` itself to grow in place.
5. **1-item tuple mistake:** `(1)` is an `int`, not a `tuple`—a 1-item tuple must have a trailing comma `(1,)`.

### Quick Check Questions
1. Why do we write `[system_message] + conversation[-3:]` instead of `system_message + conversation[-3:]`? *(Answer: `system_message` is a `str`, so `[system_message]` turns it into a 1-item `list` so `list + list` works.)*
2. What does `["a", "b", "c"][-0:]` return, and why? *(Answer: `["a", "b", "c"]` because `-0 == 0`, which slices from the start to the end.)*
3. What does `if not messages:` check? *(Answer: Whether `messages` is empty `[]`.)*
4. Why does `record_audit_event` use `-> None` and `.append()` while `trim_history` uses `-> list[str]` and `return`? *(Answer: `record_audit_event` updates the existing `audit_log` list in place; `trim_history` computes and returns a new trimmed list without destroying the original.)*
5. What does `if __name__ == "__main__":` do at the bottom of a Python file? *(Answer: Ensures `main()` or `run_checks()` only runs when the file is executed directly, not when imported.)*
