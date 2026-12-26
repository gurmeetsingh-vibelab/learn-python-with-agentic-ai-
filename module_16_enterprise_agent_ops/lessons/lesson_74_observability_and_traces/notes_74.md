# Lesson 74: Observability & Trace Spans

**Lesson Goal:** Instrument multi-agent workflows with OpenTelemetry-style correlation IDs (`trace_id`, `span_id`, `parent_span_id`), `@contextmanager` timing spans using `time.perf_counter()`, structured latency/token/cost/error recording, trace trees, and summary rollups.  
**Estimated Time:** 30–35 minutes  
**Prerequisites:** Modules 01–15 (context managers, generators, `try/except/finally`, `time`, dataclasses)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| `trace_id` | Shared ID tying every step of one user request together. | A shipping tracking number shared by every warehouse scan. | `secrets.token_hex(8)` |
| `span_id` | Unique ID for one single timed operation inside a trace. | A timestamped stamp for one specific checkpoint. | `secrets.token_hex(4)` |
| `parent_span_id` | Points to the enclosing span (`None` for the root span). | Listing which folder contains each subfolder. | `parent_id = self._stack[-1].span_id` |
| `@contextmanager` | Decorator turning a generator with one `yield` into a `with` block. | Automatically starting and stopping a stopwatch around a task. | `with tracer.span("agent.run") as sp:` |
| `time.perf_counter()` | High-resolution monotonic clock built for measuring durations. | A race stopwatch that never jumps backward during NTP sync. | `(time.perf_counter() - t0) * 1000` |
| **Trace tree** | Indented view showing root → agent → tool call nesting. | An org chart showing who delegated work to whom. | `tracer.build_tree()` |
| **Summary rollup** | Aggregated KPIs across all spans (count, errors, tokens, USD). | The receipt total at the bottom of an itemized bill. | `tracer.summary()` |

---

## Part 1: Core Python — Step by Step

### 1.1 Timing with `time.perf_counter()`
Always use `time.perf_counter()` (not `time.time()`) for latency measurements because it is monotonic and accurate to microseconds:

```python
import time
t0 = time.perf_counter()
time.sleep(0.005)
print(f"{(time.perf_counter() - t0) * 1000 >= 4.0}")
```

**Exact output:**
```text
True
```

### 1.2 Writing a `@contextmanager` That Always Cleans Up
Wrap `yield` in `try / except / finally` so timings and stack pops still run even when an exception happens—and re-raise so you never silently swallow errors:

```python
from contextlib import contextmanager

@contextmanager
def timed_step(name: str):
    print(f"start {name}")
    try:
        yield name
    except Exception as exc:
        print(f"error {name}: {exc}")
        raise
    finally:
        print(f"end {name}")

with timed_step("retrieve"):
    print("inside retrieve")
```

**Exact output:**
```text
start retrieve
inside retrieve
end retrieve
```

### 1.3 Correlation IDs with `secrets.token_hex()`
`secrets.token_hex(4)` generates compact, collision-resistant 8-character hex IDs with zero external dependencies:

```python
import secrets
span_id = secrets.token_hex(4)
print(len(span_id), all(c in "0123456789abcdef" for c in span_id))
```

**Exact output:**
```text
8 True
```

### 1.4 Grouping Flat Spans into a Parent → Child Map
`dict.setdefault(parent_id, []).append(span)` turns a flat list of completed spans into a traversable tree in O(n) time:

```python
spans = [("root", None), ("child", "root")]
children: dict[str | None, list[str]] = {}
for name, parent in spans:
    children.setdefault(parent, []).append(name)
print(children)
```

**Exact output:**
```text
{None: ['root'], 'root': ['child']}
```

---

## Part 2: Agentic AI Connection

When a multi-agent run returns a slow or expensive answer, plain `print()` logs cannot tell you **which agent or tool caused it**. OpenTelemetry-style spans solve this immediately:

- **Cost attribution:** Know exact tokens and USD spent per specialist (`agent.diagnostics` vs. `agent.verifier`) and per tool call.
- **Latency bottlenecks:** Spot whether `tool.fetch_error_logs` or `agent.verifier` dominates wall-clock time.
- **Root-cause errors:** Catch `TimeoutError: billing replica timed out` on the exact span where it occurred without hiding the error from callers.
- **Vendor portability:** This exact schema (`trace_id`, `span_id`, `parent_span_id`, `attributes`, `status`) exports cleanly to Jaeger, Tempo, LangSmith, or Arize Phoenix later.

---

## Part 3: Line-by-Line Walkthrough of `example_74.py`

In [`example_74.py`](example_74.py):

- **Lines 24–37:** Defines `SpanRecord` storing `trace_id`, `span_id`, `parent_span_id`, `name`, `status`, `latency_ms`, `tokens`, `cost_usd`, `error`, and `attributes`.
- **Lines 40–69:** Implements `AgentTracer`:
  - Maintains `self._stack` to automatically link nested `with tracer.span(...)` calls to their enclosing `parent_span_id`.
  - Records exceptions onto `record.status = "error"` and `record.error`, then **re-raises** them.
  - Always computes `latency_ms`, pops `self._stack`, and appends to `self.spans` inside `finally`.
- **Lines 71–89:** `build_tree()` indexes spans by `parent_span_id` and recursively prints an indented trace tree.
- **Lines 91–101:** `summary()` aggregates `span_count`, `error_count`, `total_tokens`, `total_cost_usd`, and `root_latency_ms`.
- **Lines 104–136:** Runs a nested `supervisor.run` trace with a healthy diagnostics tool call, a simulated `TimeoutError` on `tool.query_billing_db`, and a verifier span.

**Exact output of `python3 module_16_enterprise_agent_ops/lessons/lesson_74_observability_and_traces/example_74.py`:**
```text
=== Trace Tree ===
- supervisor.run [status=ok] tokens=0 cost=$0.0000 lat=12.534ms
  - agent.diagnostics [status=ok] tokens=320 cost=$0.0032 lat=10.301ms
    - tool.fetch_error_logs [status=ok] tokens=80 cost=$0.0008 lat=5.104ms
  - tool.query_billing_db [status=error] tokens=40 cost=$0.0004 lat=0.014ms error=TimeoutError: billing replica timed out
  - agent.verifier [status=ok] tokens=110 cost=$0.0011 lat=2.124ms

=== Trace Summary ===
{'trace_id': 'trace-demo-0001', 'span_count': 5, 'error_count': 1, 'total_tokens': 550, 'total_cost_usd': 0.0055, 'root_latency_ms': 12.534}
```

---

## Part 4: Common Errors & Fixes

1. **Forgetting `yield` inside a `@contextmanager`**
   ```text
   TypeError: 'str' object is not an iterator
   ```
   **Fix:** A `@contextmanager` function must be a generator using `yield`, not `return`.

2. **Reading the top of an empty span stack**
   ```text
   IndexError: list index out of range
   ```
   **Fix:** Always guard with `parent_id = self._stack[-1].span_id if self._stack else None`.

3. **Yielding twice inside a `@contextmanager`**
   ```text
   RuntimeError: generator didn't stop
   ```
   **Fix:** Yield exactly once inside the context manager body.

4. **Subtracting an uninitialized start timestamp**
   ```text
   TypeError: unsupported operand type(s) for -: 'float' and 'NoneType'
   ```
   **Fix:** Initialize `t0 = time.perf_counter()` immediately before entering the `try:` block.

---

## Part 5: Quick Check Quiz

1. **What should `parent_span_id` be for the outermost root span?**
   <details><summary>Answer</summary><code>None</code>. Every nested span inside it sets <code>parent_span_id</code> to the enclosing span's <code>span_id</code>.</details>

2. **Why re-raise the exception inside `span()` instead of swallowing it?**
   <details><summary>Answer</summary>Observability should observe failures, not hide them. Re-raising preserves normal error handling while still recording <code>status="error"</code> and the error message.</details>

3. **Why put `self._stack.pop()` inside `finally:`?**
   <details><summary>Answer</summary>If an exception occurs inside the span and you only popped after <code>yield</code>, the failed span would stay stuck on the stack and corrupt every subsequent span's parent link.</details>

4. **Why prefer `time.perf_counter()` over `time.time()`?**
   <details><summary>Answer</summary><code>time.perf_counter()</code> is monotonic and higher resolution, making it immune to wall-clock adjustments.</details>

### Mini Extension Challenge
Add a `to_jsonl()` method to `AgentTracer` that serializes each `SpanRecord` as a single JSON line (`json.dumps(dataclasses.asdict(sp))`) so traces can be piped directly into log collectors or offline dashboards.

---

## Run Commands

```bash
python3 module_16_enterprise_agent_ops/lessons/lesson_74_observability_and_traces/example_74.py
python3 module_16_enterprise_agent_ops/lessons/lesson_74_observability_and_traces/exercise_74.py
python3 module_16_enterprise_agent_ops/lessons/lesson_74_observability_and_traces/solution_74.py
```
