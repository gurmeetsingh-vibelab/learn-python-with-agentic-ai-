# Lesson 04: Lists, Tuples & Sliding Conversation History

---

## Part 1: Core Python — Lists (`list`), Slicing, References & Tuples (`tuple`)

### 1.1 Lists (`list`) — Ordered, Mutable Sequences
A `list` holds an ordered collection of items inside square brackets `[ ]`, and you can add, remove, or update items in place:
```python
steps = ["parse_input", "lookup_user"]
steps.append("call_tool")         # Adds to the end -> ['parse_input', 'lookup_user', 'call_tool']
steps.insert(0, "system_prompt")  # Inserts at index 0
last = steps.pop()                # Removes and returns the last item ('call_tool')
```

### 1.2 Indexing & Slicing (`items[start:stop:step]`)
Python indexes from `0` forward and `-1` backward:
```python
msgs = ["sys", "u1", "a1", "u2", "a2"]
#        0      1     2     3     4
#       -5     -4    -3    -2    -1

print(msgs[0])     # 'sys'  (first)
print(msgs[-1])    # 'a2'   (last)
print(msgs[1:4])   # ['u1', 'a1', 'u2'] (index 1, 2, 3 — stop index 4 excluded!)
print(msgs[1:])    # ['u1', 'a1', 'u2', 'a2'] (everything from index 1 to end)
print(msgs[-2:])   # ['u2', 'a2'] (last 2 items)
```
**Safe edge case:** Slicing never crashes even if you ask for more items than exist! `["a", "b"][-10:]` safely returns `["a", "b"]`.

### 1.3 List Copying vs. Shared References (Classic Python Trap!)
Assigning `b = a` does **not** copy the list—both `a` and `b` point to the **same** list in memory!
```python
a = [1, 2]
b = a           # Same list!
b.append(3)
print(a)        # [1, 2, 3]  <-- `a` changed too!

c = list(a)     # Real shallow copy (or `a.copy()`, or `a[:]`)
c.append(4)
print(a)        # [1, 2, 3]  <-- `a` stays safe!
```

### 1.4 Tuples (`tuple`) — Ordered, Immutable Records
A `tuple` uses parentheses `( )` and **cannot** be modified after creation:
```python
audit_entry = (1, "check_health", "ok")
step, tool, outcome = audit_entry   # Tuple unpacking

# audit_entry[2] = "failed"  --> TypeError: 'tuple' object does not support item assignment
```
**1-item tuple syntax:** `(42)` is just the integer `42`; a 1-item tuple requires a trailing comma: `(42,)`.

| Comparison | `list` `[1, 2]` | `tuple` `(1, 2)` |
| :--- | :--- | :--- |
| Mutable? | Yes (`.append()`, `.pop()`) | No (locked) |
| Can be a `dict` key or inside a `set`? | **No** (unhashable) | **Yes** (hashable!) |
| Typical Agentic Use | Conversation message buffer | Audit events, `(tool_name, arg)` signatures |

---

## Part 2: Why This Matters in Agentic AI

An LLM API has **no built-in memory between calls**—every request must re-send the conversation history from the start:
1. **`list` as the Conversation Buffer:** `[system_msg, user_1, assistant_1, tool_1, user_2, ...]`.
2. **`tuple` as Immutable Audit & Cache Keys:** Audit logs `(step, tool_name, status)` stay tamper-proof, and `(tool_name, argument)` tuples can be stored inside a `set` to prevent duplicate calls!
3. **Sliding-Window Context Management:**
   - Models have strict context limits (and cost increases with every message sent).
   - If you naively slice `history[-4:]`, you accidentally delete `history[0]`—the **system instructions**!
   - Always pin `history[0]` and slice `history[1:][-recent_limit:]`.
   *(Tip: Python's `collections.deque(maxlen=N)` is also great when you want a fixed-size rolling buffer that automatically drops the oldest item on `.append()`.)*

---

## Part 3: Walkthrough of `example_04.py`

In [example_04.py](example_04.py):
1. **Part A (`Simple List & Tuple Basics`):**
   - Creates `tasks`, appends `"solve_exercise"`, checks `[0]`, `[-1]`, `[-2:]`, and unpacks `("Asha", 100)`.
2. **Part B (`Sliding Context Window & Audit Log`):**
   - `apply_sliding_window(messages, max_recent_turns)`:
     - Guards against an empty list (`if not messages: return []`).
     - Separates `system_message = messages[0]` and `conversation = messages[1:]`.
     - If `max_recent_turns <= 0`, returns `[system_message]` instead of letting `conversation[-0:]` return the whole list! *(Notice why that `if max_recent_turns <= 0:` check is essential: in Python, `items[-0:]` equals `items[0:]`—the ENTIRE list!)*
     - Combines `[system_message] + conversation[-max_recent_turns:]`.
   - Iterates `audit_log` with `for step, action, outcome in audit_log:` to print each immutable tuple cleanly.

---

## Part 4: Guide for `exercise_04.py`

In [exercise_04.py](exercise_04.py), complete two functions:

1. **`trim_history(messages, max_total_messages)`**
   - Notice the parameter is `max_total_messages` (including the system message!), whereas `example_04.py` used `max_recent_turns`.
   - Edge cases:
     - `messages == []` or `max_total_messages <= 0` -> `[]`.
     - `max_total_messages == 1` -> `[messages[0]]`.
     - Otherwise `keep_recent = max_total_messages - 1`, return `[messages[0]] + messages[1:][-keep_recent:]`.

2. **`record_audit_event(audit_log, tool_name, success)`**
   - Compute `next_step = len(audit_log) + 1`.
   - Append `(next_step, tool_name, success)` in place.

Run both files:
```bash
python module_02_data_structures_and_tool_memory/lessons/lesson_04_lists_tuples_and_conversation_history/example_04.py
python module_02_data_structures_and_tool_memory/lessons/lesson_04_lists_tuples_and_conversation_history/exercise_04.py
```

---

## Common Pitfalls

1. **The `-0:` slicing trap:** `items[-0:]` is the same as `items[0:]` (all items!), NOT `[]`. Always handle `<= 0` explicitly.
2. **Dropping `history[0]`:** Never slice `history[-N:]` directly without re-attaching the pinned system prompt.
3. **Mutating a list while looping over it:** Removing items inside `for x in items:` skips elements; build a new filtered list instead.

### Quick Check Questions
1. What does `["a", "b", "c"][-0:]` return in Python, and why is that tricky? *(Answer: `["a", "b", "c"]` because `-0 == 0`!)*
2. Why can a `tuple` be placed in a `set`, while a `list` cannot? *(Answer: Tuples of immutable items are hashable; lists are mutable and unhashable.)*
3. If `a = [1, 2]` and `b = a`, what happens to `a` after `b.append(3)`? *(Answer: `a` becomes `[1, 2, 3]` because both point to the same list.)*
