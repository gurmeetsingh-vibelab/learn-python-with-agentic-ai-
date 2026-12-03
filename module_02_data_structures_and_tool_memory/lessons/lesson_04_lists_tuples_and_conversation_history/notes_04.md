# Lesson 04: Lists, Tuples & Sliding Conversation History

---

## Part 1: Core Python — Lists, Tuples & Sliding Conversation History

So far, each variable stored **one** value (`name = "Asha"`). When you need to store **multiple items in order**, Python gives you two essential sequence types: **`list`** and **`tuple`**.

### Lists (`list`) — Ordered & Changeable
A `list` uses square brackets `[ ]`. Think of it like a to-do list: you can add new items, inspect any position, or slice a sub-section.

```python
tasks = ["wake up", "study python", "build agent"]
```

**Indexing (Zero-Based!):** Python starts counting at `0`, NOT `1`:
- `tasks[0]` -> `"wake up"` (first item)
- `tasks[1]` -> `"study python"` (second item)
- `tasks[-1]` -> `"build agent"` (last item! Negative indexes count from the end)

**Slicing (`list[start:end]`):** Grab a chunk without changing the original list:
- `tasks[1:]` -> `["study python", "build agent"]` (everything from index 1 onward)
- `tasks[-2:]` -> `["study python", "build agent"]` (last 2 items)

**Adding & Checking Length:**
- `tasks.append("run tests")` adds `"run tests"` to the end of `tasks`.
- `len(tasks)` returns how many items are in the list.

### Tuples (`tuple`) — Ordered & Unchangeable (Immutable)
A `tuple` uses parentheses `( )`. Once created, its contents **cannot be modified**.

```python
point = (10, 20)
x, y = point   # Tuple unpacking: x becomes 10, y becomes 20
```
If you try `point[0] = 99`, Python raises a `TypeError` to protect the data from accidental changes.

| Feature | `list` `[1, 2, 3]` | `tuple` `(1, 2, 3)` |
| :--- | :--- | :--- |
| Mutable (can add/remove/edit)? | **Yes** | **No** (locked after creation) |
| Ordered & supports indexing? | Yes | Yes |
| Best used for | Growing collections (chat messages, tasks) | Fixed records (step logs, coordinates) |

---

## Part 2: Why This Matters in Agentic AI

An LLM is **stateless**—it does not remember previous messages unless your Python code sends the conversation history back on every call!
- **`list` stores the conversation buffer:** `[system_prompt, user_msg_1, assistant_msg_1, tool_msg_1, ...]`.
- **`tuple` stores immutable audit events:** `(step_number, tool_name, status)` so historical logs cannot be silently overwritten by later code.

### The Sliding-Window Pattern
If a conversation grows forever, it overflows the model's **context window** and raises API costs. Agents solve this with a **sliding window**: keep index `0` (the pinned system prompt) plus only the most recent `N` messages from `history[1:]`.

---

## Part 3: Walkthrough of `example_04.py`

In [example_04.py](example_04.py):
1. **Part A (Simple Basics):** Creates a `list` of tasks, appends an item, demonstrates positive/negative indexing (`[0]`, `[-1]`) and slicing (`[-2:]`), and unpacks a simple `tuple`.
2. **Part B (Sliding Window & Audit Log):**
   - `apply_sliding_window(messages, max_recent_turns)` pins `messages[0]` (the system instructions) and slices `conversation[-max_recent_turns:]` from `messages[1:]`.
   - `audit_log` stores `(step, action, outcome)` tuples and loops over them with tuple unpacking (`for step, action, outcome in audit_log:`).

---

## Part 4: Guide for `exercise_04.py`

Open [exercise_04.py](exercise_04.py) and complete two functions:
1. `trim_history(messages, max_total_messages)`:
   - Return `[]` if `messages` is empty (`not messages`) or `max_total_messages <= 0`.
   - Return `[messages[0]]` if `max_total_messages == 1`.
   - Otherwise keep `messages[0]` plus the last `max_total_messages - 1` items of `messages[1:]`.
2. `record_audit_event(audit_log, tool_name, success)`:
   - Compute `next_step = len(audit_log) + 1`.
   - Append `(next_step, tool_name, success)` to `audit_log`.

Run `example_04.py` and `exercise_04.py`:
```bash
python module_02_data_structures_and_tool_memory/lessons/lesson_04_lists_tuples_and_conversation_history/example_04.py
python module_02_data_structures_and_tool_memory/lessons/lesson_04_lists_tuples_and_conversation_history/exercise_04.py
```

---

## Common Pitfalls

1. **Dropping the System Prompt during truncation:** Writing `history[-4:]` accidentally slices off `history[0]` (the system instructions)! Always preserve `history[0]` and slice `history[1:]`.
2. **Remembering 0-based indexing:** The first item is `items[0]`, and `items[-1]` is the last item.
3. **Single-item tuple syntax:** `(42)` is just the integer `42`; a 1-item tuple needs a trailing comma `(42,)`.

### Quick Check Questions
1. What is the key difference between a Python `list` and a `tuple`?
2. Why should `system_prompt` stay pinned at index `0` when applying a sliding window?
3. What does `items[-2:]` return if `items = ["a", "b", "c", "d"]`?
