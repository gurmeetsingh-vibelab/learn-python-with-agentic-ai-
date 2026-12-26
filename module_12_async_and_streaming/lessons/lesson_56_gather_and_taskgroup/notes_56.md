# Lesson 56: `asyncio.gather` & `TaskGroup`

**Lesson Goal:** Fan out across multiple independent agent tools in parallel using `asyncio.create_task()`, `asyncio.gather(..., return_exceptions=True)`, and Python 3.11+ `asyncio.TaskGroup` with `except*` and `ExceptionGroup`.  
**Estimated Time:** 30–35 minutes  
**Prerequisites:** Modules 01–11 (`try`/`except`, exceptions, type hints) & Lessons 54–55

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **Task** | A coroutine already scheduled on the event loop to run right away. | An order ticket already pinned to the kitchen line. | `t = asyncio.create_task(coro)` |
| `asyncio.create_task()` | Wraps a coroutine in a `Task` so it runs concurrently in the background. | Dispatching a runner immediately instead of waiting. | `t = asyncio.create_task(fn(), name="db")` |
| `asyncio.gather(*coros)` | Runs awaitables concurrently and returns results in **input order**. | Sending 5 couriers and collecting replies in numbered folders. | `res = await asyncio.gather(a(), b())` |
| `return_exceptions=True` | Returns exception objects inside the result list instead of crashing. | Marking a missing parcel "damaged" without cancelling the route. | `asyncio.gather(a(), b(), return_exceptions=True)` |
| **Structured concurrency** | Guarantees every child task finishes or cancels before leaving its scope. | A hike leader who waits until every hiker is back at the bus. | `async with asyncio.TaskGroup() as tg:` |
| `asyncio.TaskGroup` | Python 3.11+ scope that spawns child tasks and cancels siblings on error. | A team pod: if one member hits an emergency, all abort safely. | `tg.create_task(worker(x))` |
| `ExceptionGroup` | Container exception holding one or more errors raised inside a `TaskGroup`. | An incident folder bundling all alarms that went off at once. | `ExceptionGroup("...", [ValueError(...)])` |
| `except*` | Special clause matching subsets of exceptions inside an `ExceptionGroup`. | Sorting mail by type without dropping the other envelopes. | `except* ValueError as eg:` |

---

## Part 1: Core Python — Step by Step

### 1.1 Scheduling Background Work with `create_task()`
If you `await a()` then `await b()`, they run sequentially. Wrapping them in `asyncio.create_task()` starts **both** on the event loop right away:

```python
t1 = asyncio.create_task(run_research_tool("docs", 0.01), name="docs-task")
t2 = asyncio.create_task(run_research_tool("metrics", 0.01), name="metrics-task")
r1, r2 = await t1, await t2
```

Always keep a reference to every task you create and await it—or better yet, use `gather()` or `TaskGroup` so tasks are never orphaned.

### 1.2 Partial-Failure Resilience with `gather(..., return_exceptions=True)`
By default, `asyncio.gather()` re-raises the **first** error while siblings keep running in the background. Passing `return_exceptions=True` collects both successful values and exceptions in the exact input order:

```python
raw = await asyncio.gather(ok_a(), failing_b(), ok_c(), return_exceptions=True)
for item in raw:
    if isinstance(item, BaseException):
        errors.append(f"{type(item).__name__}: {item}")
    else:
        successes.append(item)
```

### 1.3 Structured Concurrency with `asyncio.TaskGroup` (Python 3.11+)
`asyncio.TaskGroup` fixes the classic flaw of orphaned background tasks:
- Inside `async with asyncio.TaskGroup() as tg:`, call `tg.create_task(...)` to launch child tasks.
- Exiting the `async with` block **automatically waits** for all child tasks to finish.
- If **any** task raises a non-cancel exception, `TaskGroup` **cancels all remaining siblings**, waits for their cleanup to complete, and raises an `ExceptionGroup` bundling every error.
- After a clean exit, retrieve each result with `task.result()`.

### 1.4 Splitting Errors with `except*`
An `ExceptionGroup` can hold multiple error types at once (for example, one `ValueError` *and* one `TimeoutError`). `except*` lets you handle each subset independently:

```python
except* ValueError as eg:
    print([str(e) for e in eg.exceptions])
except* TimeoutError as eg:
    print([str(e) for e in eg.exceptions])
```

Unlike normal `except`, **multiple** `except*` blocks can run for the same `ExceptionGroup`—each peels off the matching errors and passes the rest down.

---

## Part 2: Agentic AI Connection

When should an agent pick `gather(..., return_exceptions=True)` vs. `TaskGroup`?

| Scenario | Best Choice | Why |
| :--- | :--- | :--- |
| Deep research across 5 independent sources where 4/5 is still useful | `gather(..., return_exceptions=True)` (or `TaskGroup` with per-worker `try/except`) | Partial-failure resilience: one upstream `503` shouldn't erase 4 good findings. |
| Critical multi-step transaction (e.g., charge card + reserve stock + send ticket) | `asyncio.TaskGroup` (fail-fast) | If one required step fails, siblings cancel immediately so cleanup runs cleanly. |
| Guaranteeing zero leaked background tasks on user abort | `asyncio.TaskGroup` | Structured exit guarantees every worker finishes or cancels before continuing. |

---

## Part 3: Line-by-Line Walkthrough of `example_56.py`

1. **`run_research_tool(...)` (lines 13–27):** Simulates an async tool call that returns a finding dict, raises an injected error, or catches `asyncio.CancelledError` purely to log `[CANCELLED]` before **re-raising** (`raise`—never swallow `CancelledError`!).
2. **`demo_create_task()` (lines 30–36):** Spawns two named tasks (`docs-task`, `metrics-task`) and awaits both.
3. **`demo_gather_partial_failure()` (lines 39–57):** Fans out across 5 independent research tools where `sec_filings` raises `ConnectionError("upstream 503")`. Using `return_exceptions=True` preserves the 4 successful findings and logs the 1 warning.
4. **`demo_taskgroup_structured()` happy path (lines 61–67):** Launches `wiki`, `papers`, and `benchmarks` inside `async with asyncio.TaskGroup() as tg:` and reads `[t.result()['tool'] for t in tasks]` after exit.
5. **`demo_taskgroup_structured()` error path (lines 69–78):** Launches `slow_web` (50 ms) alongside two failing tasks (`ValueError` and `TimeoutError` at 10 ms). `TaskGroup` immediately cancels `slow_web`, then `except* ValueError` and `except* TimeoutError` *both* fire to process their respective subsets.

**Verified output from `example_56.py`:**
```text
--- 1. asyncio.create_task() ---
  docs-task -> Verified insight from docs
  metrics-task -> Verified insight from metrics

--- 2. asyncio.gather(..., return_exceptions=True) across 5 tools ---
  Succeeded: 4/5 | Failed: 1/5
  [OK]   web_search
  [OK]   internal_wiki
  [OK]   github_issues
  [OK]   news_feed
  [WARN] ConnectionError: upstream 503

--- 3. asyncio.TaskGroup() happy path ---
  All 3 tasks finished cleanly: ['wiki', 'papers', 'benchmarks']

--- 4. asyncio.TaskGroup() + except* on failure ---
  [CANCELLED] slow_web
  Caught ValueError group: ['empty query']
  Caught TimeoutError group: ['db timeout']
```

---

## Part 4: Common Errors & Fixes

All four outputs below were reproduced verbatim on Python 3.12.16:

### 1. Calling `asyncio.create_task()` with no running event loop
```text
RuntimeError: no running event loop
```
**Fix:** Call `asyncio.create_task()` only inside an `async def` running under `asyncio.run()`.

### 2. Forgetting `isinstance(item, BaseException)` after `return_exceptions=True`
```text
TypeError: 'ConnectionError' object is not subscriptable
```
**Fix:** Always branch on `if isinstance(item, BaseException):` before indexing a result dict from `gather(..., return_exceptions=True)`.

### 3. Unhandled `TaskGroup` failures raise `ExceptionGroup`
```text
  | ExceptionGroup: unhandled errors in a TaskGroup (2 sub-exceptions)
  +-+---------------- 1 ----------------
    |   ValueError: a
    +---------------- 2 ----------------
    |   ValueError: b
```
*(Excerpted from full Python 3.12 traceback.)*  
**Fix:** Catch subsets with `except* ValueError as eg:` or isolate expected per-tool errors inside each worker coroutine.

### 4. Mixing `except` and `except*` on the same `try` block
```text
  File "<string>", line 5
    except* RuntimeError:
    ^^^^^^^
SyntaxError: cannot have both 'except' and 'except*' on the same 'try'
```
**Fix:** Use either all `except` clauses or all `except*` clauses on a given `try` statement.

---

## Part 5: Quick Check Quiz & Mini Challenge

1. **In what order does `asyncio.gather(a(), b(), c())` return its results?**
   <details><summary>Show Answer</summary>Always in input order <code>[result_a, result_b, result_c]</code>, regardless of which task finished first.</details>

2. **Why must a worker coroutine re-raise `asyncio.CancelledError` after logging cleanup?**
   <details><summary>Show Answer</summary>Swallowing <code>CancelledError</code> breaks structured cancellation in <code>TaskGroup</code> and <code>asyncio.timeout()</code>, causing hangs.</details>

3. **What makes `TaskGroup` safer than bare `create_task()` calls?**
   <details><summary>Show Answer</summary>On exit, <code>TaskGroup</code> guarantees every child task has finished or been cancelled and awaited—preventing orphaned background tasks.</details>

4. **Can two different `except*` clauses execute for one `ExceptionGroup`?**
   <details><summary>Show Answer</summary>Yes! If the group contains both a <code>ValueError</code> and a <code>TimeoutError</code>, both <code>except* ValueError</code> and <code>except* TimeoutError</code> run with their respective sub-groups.</details>

### Mini Extension Challenge
Add a 4th task raising `KeyError("missing field")` inside `demo_taskgroup_structured()` in `example_56.py` and handle it with an `except* KeyError` clause.

---

## Run Commands

Run from the repository root (`learn-python-with-agentic-ai-`):

```bash
python3 module_12_async_and_streaming/lessons/lesson_56_gather_and_taskgroup/example_56.py
python3 module_12_async_and_streaming/lessons/lesson_56_gather_and_taskgroup/exercise_56.py
python3 module_12_async_and_streaming/lessons/lesson_56_gather_and_taskgroup/solution_56.py
```
