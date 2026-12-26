# Lesson 45: Frozen Dataclasses & Snapshots

**Lesson Goal:** Build tamper-proof audit events and resumable JSON-ready state snapshots using `@dataclass(frozen=True)`, `FrozenInstanceError`, `dataclasses.replace()`, and `dataclasses.asdict()`.  
**Estimated Time:** 25–30 minutes  
**Prerequisites:** Lesson 44 (`@dataclass`, `default_factory`, nesting), Module 05 (tuples), Module 06 (`json.dumps` / `json.loads`)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| `@dataclass(frozen=True)` | Makes a dataclass read-only after creation. | Sealing a printed receipt inside laminated plastic. | `@dataclass(frozen=True)` |
| `FrozenInstanceError` | Error raised when code tries to edit or delete a field on a frozen object. | Tamper alarm firing when someone tries to erase a receipt line. | `except FrozenInstanceError:` |
| `dataclasses.replace()` | Creates a *new* copy with specific fields changed, leaving the original untouched. | Photocopying a draft and editing the new version while archiving the old. | `replace(s1, step=2)` |
| `dataclasses.asdict()` | Recursively converts a dataclass (and nested dataclasses) into plain dicts/lists. | Unpacking a bento box into plain JSON-friendly bowls. | `payload = asdict(snap)` |
| **Snapshot** | A frozen point-in-time capture of an agent's complete state. | A video-game save slot you can reload later. | `StateSnapshot(...)` |
| **Round-trip** | Converting object -> JSON -> object and getting an equal result (`==`). | Packing furniture into boxes, shipping it, and reassembling identically. | `rebuilt == snap_v2` |
| **Hashable** | Safe to put in a `set` or use as a `dict` key (frozen + immutable fields). | Giving every sealed file a permanent fingerprint. | `seen.add(event)` |

---

## Part 1: Core Python — Step by Step

### 1.1 Freezing a Dataclass
Adding `frozen=True` prevents accidental edits after creation:
```python
from dataclasses import dataclass, replace, asdict

@dataclass(frozen=True)
class TokenCounter:
    session: str
    tokens: int = 0

t1 = TokenCounter("s1", 40)
t2 = replace(t1, tokens=95)
print(t1, t2)
print(asdict(t2))
```
Output:
```text
TokenCounter(session='s1', tokens=40) TokenCounter(session='s1', tokens=95)
{'session': 's1', 'tokens': 95}
```
Notice `t1.tokens` stayed `40`! Instead of overwriting `t1` in place, `replace()` built a brand-new `TokenCounter`.

### 1.2 Why Tuples Pair Naturally with `frozen=True`
Freezing a dataclass blocks reassigning `snap.tags = ...`, **but** if `tags` were a mutable `list`, code could still call `snap.tags.append("oops")`! Using **`tuple`** (`tags: tuple[str, ...] = ()` and `events: tuple[AuditEvent, ...] = ()`) makes the snapshot *deeply* immutable and **hashable**.

### 1.3 Converting to JSON with `asdict()`
Python's `json.dumps()` only understands basic JSON types (`dict`, `list`, `str`, `int`, `float`, `bool`, `None`). Call `asdict(snapshot)` first to recursively turn nested dataclasses into plain dicts, and tuples into JSON arrays (lists).

---

## Part 2: Agentic AI Connection

When an agent crashes at step 4 of a multi-step incident investigation, you want two guarantees:

1. **Tamper-proof audit logs:** Once `AuditEvent(step=1, event_type="tool_call", detail="read_log(app.log)")` is recorded, no later bug should be able to overwrite what actually happened. `frozen=True` turns silent corruption into a loud `FrozenInstanceError`.
2. **Resumable checkpoints:** Saving `StateSnapshot` via `asdict()` + `json.dumps()` lets you pause a workflow for human approval (Module 15) or save it to SQLite (Module 13), then reload it later with `snapshot_from_dict()` and keep going from the exact step where it stopped!

Because `replace()` never destroys `snap_v1`, you even get **time-travel debugging**: compare `snap_v1` vs `snap_v2` side-by-side to see exactly what changed on step 2.

---

## Part 3: Line-by-Line Walkthrough of `example_45.py`

1. **`AuditEvent` (lines 8–13):** Frozen dataclass recording `step`, `event_type`, `detail`, and `ok`.
2. **`StateSnapshot` (lines 16–23):** Frozen dataclass storing `session_id`, `step`, `status`, `tokens_used`, `tags` (tuple), and `events` (tuple of `AuditEvent`).
3. **`snapshot_from_dict(data)` (lines 26–44):** Reconstructs nested `AuditEvent` objects and converts JSON lists back into `tuple`s so the rebuilt snapshot matches the original *exactly*.
4. **`main()` (lines 47–84):**
   - Attempts `ev1.detail = "tampered"` and catches `FrozenInstanceError`.
   - Creates `snap_v1`, then evolves it into `snap_v2` with `replace()` — concatenating `snap_v1.events + (ev2,)` creates a brand-new tuple without mutating `snap_v1`.
   - Converts `snap_v2` using `asdict()` and `json.dumps(..., indent=2)`.
   - Parses the JSON back with `json.loads()` and `snapshot_from_dict()`, verifying `rebuilt == snap_v2` is `True`.

### Exact Output of `example_45.py`

```text
=== Lesson 45: Frozen Dataclasses & Snapshots ===
Mutation blocked: cannot assign to field 'detail'
snap_v1 unchanged step/status: 1 running
snap_v2 updated step/status: 2 completed
JSON snapshot:
{
  "session_id": "sess-45",
  "step": 2,
  "status": "completed",
  "tokens_used": 125,
  "tags": [
    "incident",
    "prod"
  ],
  "events": [
    {
      "step": 1,
      "event_type": "tool_call",
      "detail": "read_log(app.log)",
      "ok": true
    },
    {
      "step": 2,
      "event_type": "finish",
      "detail": "summary delivered",
      "ok": true
    }
  ]
}
Round-trip equals original?: True
```

---

## Part 4: Common Errors & Fixes (Verbatim Python 3.12 Output)

### 1. Assigning to a Frozen Field -> `FrozenInstanceError`
```text
Traceback (most recent call last):
  File "<string>", line 8, in <module>
  File "<string>", line 4, in __setattr__
dataclasses.FrozenInstanceError: cannot assign to field 'detail'
```
**Fix:** Use `dataclasses.replace(ev, detail="new value")` to create an updated copy instead of mutating in place.

### 2. Deleting a Frozen Field -> `FrozenInstanceError`
```text
Traceback (most recent call last):
  File "<string>", line 8, in <module>
  File "<string>", line 4, in __delattr__
dataclasses.FrozenInstanceError: cannot delete field 'detail'
```
**Fix:** Frozen instances block both assignment and deletion. Construct a new instance if data changes.

### 3. Passing a Dataclass Directly to `json.dumps()` -> `TypeError`
```text
TypeError: Object of type AuditEvent is not JSON serializable
```
**Fix:** Convert first with `asdict(ev)`: `json.dumps(asdict(ev))`.

### 4. Hashing a Frozen Dataclass Containing a `list` -> `TypeError`
```text
Traceback (most recent call last):
  File "<string>", line 6, in <module>
  File "<string>", line 3, in __hash__
TypeError: unhashable type: 'list'
```
**Fix:** Store `tuple[str, ...]` instead of `list[str]` inside frozen dataclasses you want to hash or keep strictly immutable.

### 5. Typo in Field Name Passed to `replace()` -> `TypeError`
```text
Traceback (most recent call last):
  File "<string>", line 6, in <module>
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/dataclasses.py", line 1588, in replace
    return obj.__class__(**changes)
           ^^^^^^^^^^^^^^^^^^^^^^^^
TypeError: Snap.__init__() got an unexpected keyword argument 'steps'
```
**Fix:** Check exact field names (`step=2`, not `steps=2`).

---

## Part 5: Quick Check Quiz

1. What exception does Python raise if you try to assign `ev.detail = "tampered"` on a `@dataclass(frozen=True)`?
2. Why does `StateSnapshot` use `tuple[AuditEvent, ...]` instead of `list[AuditEvent]`?
3. Does `replace(snap_v1, step=2)` modify `snap_v1`?
4. Why is `snapshot_from_dict()` careful to wrap `data["tags"]` and `data["events"]` in `tuple(...)`?
5. What happens if you call `json.dumps(snap_v2)` without `asdict(snap_v2)`?

<details>
<summary><b>Click to reveal answers</b></summary>

1. `dataclasses.FrozenInstanceError` (a subclass of `AttributeError`).
2. A `list` can still be mutated via `.append()` even inside a frozen dataclass, and lists are unhashable. Tuples keep the snapshot deeply immutable and hashable.
3. No — `replace()` returns a brand-new `StateSnapshot` instance and leaves `snap_v1` untouched.
4. `json.loads()` turns JSON arrays into Python `list`s. Converting them back to `tuple`s ensures the rebuilt snapshot matches the original (`rebuilt == snap_v2`).
5. Python raises `TypeError: Object of type StateSnapshot is not JSON serializable`.

</details>

### Mini Extension Challenge
Add a `failed_events(snapshot)` helper function returning a tuple containing only `AuditEvent` records where `event.ok is False`, and verify it works cleanly on a frozen `StateSnapshot`.

---

## Run Commands

```bash
python3 module_09_classes_and_agent_state/lessons/lesson_45_frozen_dataclasses_and_snapshots/example_45.py
python3 module_09_classes_and_agent_state/lessons/lesson_45_frozen_dataclasses_and_snapshots/exercise_45.py
python3 module_09_classes_and_agent_state/lessons/lesson_45_frozen_dataclasses_and_snapshots/solution_45.py
```
