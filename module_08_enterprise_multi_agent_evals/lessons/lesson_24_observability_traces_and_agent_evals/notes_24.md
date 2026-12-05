# Lesson 24: Observability Trace Spans & Automated Agent Evals

You now have multi-agent handoffs (Lesson 22) and deterministic guardrails (Lesson 23). That leaves one critical question every production engineering team asks before shipping: **"How do we see what happened inside a request, and how do we prove a prompt edit didn't silently break 50 edge cases?"** In this lesson, you will build OpenTelemetry-style trace spans with `@contextmanager` and automated trajectory + CI scorecard evals.

---

## Glossary: Key Terms Used in This Lesson (With Explanations & Examples)

| Term | Plain-English Explanation | Concrete Example |
| :--- | :--- | :--- |
| **`@contextmanager`** | Decorator from `contextlib` that turns a generator function with one `yield` into a custom `with ...:` block. | `@contextmanager def timed_block(label): ...` |
| **`Iterator[None]`** | Return type hint for a `@contextmanager` generator whose `yield` produces no value (used as `with fn():` without `as var`). | `def span(self, name: str) -> Iterator[None]:` |
| **`try / finally` Around `yield`** | Ensures timing, cleanup, and span recording run on exit—even if an exception occurs inside the `with` body. | `try: yield ... finally: self.spans.append(...)` |
| **Bare `raise`** | Used inside `except Exception:` to re-throw the exact caught error with its original traceback after tagging `status = "error"`. | `except Exception: status = "error"; raise` |
| **`time.perf_counter()`** | High-resolution monotonic timer used to measure elapsed milliseconds accurately without wall-clock jumps. | `ms = (time.perf_counter() - start) * 1000` |
| **`_` Throwaway Variable** | Conventional variable name signaling to readers that a return value is intentionally discarded. | `_ = sum(range(5000))` |
| **`round(val, n)`** | Built-in function rounding a float to `n` decimal places to eliminate binary floating-point noise. | `round(sum(s.cost_usd for s in self.spans), 6)` |
| **Ternary Expression (`a if cond else b`)** | One-line conditional expression used here to return `0.0` instead of crashing with `ZeroDivisionError` when `total == 0`. | `pass_rate = (passed / total) if total > 0 else 0.0` |
| **`Span`** | Dataclass representing one timed step inside a trace: `name`, `duration_ms`, `tokens`, `cost_usd`, and `status`. | `Span("route_intent", 5.12, 120, 0.0001, "ok")` |
| **`TraceCollector`** | Per-request container holding an ordered list of child `Span`s and aggregating total tokens and USD spend. | `tracer = TraceCollector("trace-ops-88")` |
| **OpenTelemetry Pattern** | Industry standard where every request has a `trace_id` composed of nested or sequential timed `Span` records. | `with tracer.span("mcp_read_logs"): ...` |
| **`iter()` Subsequence Matching** | One-way iterator trick `all(req in it for req in required)` checking that required tools ran in order while allowing extra steps between them. | `it = iter(actual); all(req in it for req in reqs)` |
| **Trajectory Eval** | Automated test grading *which* tools an agent called, in *what order*, and within *how many steps* (`max_steps`). | `score_trajectory(["read_logs", "verify"], actual, 4)` |
| **Exact-String Assertion** | Fragile test (`assert answer == "..."`) that breaks whenever an LLM rephrases a valid answer slightly. | Brittle for LLM prose; replaced by trajectory/outcome evals |
| **CI Scorecard Gate** | Release threshold checking `pass_rate >= min_pass_rate` across a suite of eval cases before allowing deployment. | `{"total": 3, "passed": 2, "pass_rate": 0.6667, "ci_pass": True}` |
| **Generator `sum(...)`** | Memory-efficient inline aggregation (`sum(s.tokens for s in spans)` or `sum(1 for r in results if r["passed"])`) without building temporary lists. | `passed = sum(1 for r in eval_results if r["passed"])` |
| **Percentage Format (`:.2%`)** | F-string format specifier multiplying a ratio (`0.6667`) by `100` and formatting with `%` (`66.67%`). | `f"pass_rate={pass_rate:.2%}"` |

---

## Part 1: Core Python — Every Concept & Syntax Used in Lesson 24

### 1.1 Custom `with` Blocks (`@contextmanager`, `Iterator[None]`, `try / finally`, and Bare `raise`)
You have already used built-in context managers like `with open(...)` and `with conn:`. Using `contextlib.contextmanager`, you can turn a short generator function with a single `yield` into your own `with` block:
```python
import time
from contextlib import contextmanager
from typing import Iterator

@contextmanager
def timed_block(label: str) -> Iterator[None]:
    start = time.perf_counter()       # 1. Runs BEFORE entering the `with` body
    try:
        yield                         # 2. Pauses here while the `with` body executes
    finally:
        # 3. ALWAYS runs on exit—even if code inside `with` raises an exception!
        ms = (time.perf_counter() - start) * 1000
        print(f"  [Timer] {label}: {ms:.2f}ms")

with timed_block("sample_compute"):
    _ = sum(range(5000))
```
Let's unpack every single piece of syntax here from scratch:
1. **`@contextmanager`**: A decorator that wraps a generator function so Python executes everything *before* `yield` when entering `with`, and everything *after* `yield` when exiting `with`.
2. **`-> Iterator[None]`**: Because `@contextmanager` functions contain `yield`, their return type is an `Iterator`. Putting `None` inside the brackets means a bare `yield` produces `None` (so callers write `with timed_block("x"):` without `as var`).
3. **`time.perf_counter()`**: Returns a high-resolution monotonic timestamp in seconds. Subtracting `start` and multiplying by `1000` converts elapsed seconds to milliseconds; `f"{ms:.2f}ms"` prints two decimal places.
4. **Why `try / except Exception / raise / finally:` in `TraceCollector.span`?**
   Look at `TraceCollector.span` in `example_24.py`:
   ```python
   start = time.perf_counter()
   status = "ok"
   try:
       yield
   except Exception:
       status = "error"
       raise
   finally:
       ms = round((time.perf_counter() - start) * 1000, 3)
       self.spans.append(Span(name=name, duration_ms=ms, tokens=tokens, cost_usd=cost_usd, status=status))
   ```
   - If the `with` block raises an error (say `ConnectionError`), `except Exception:` flips `status = "error"`, and then **bare `raise`** re-throws that exact error with its original stack trace (never swallowing failures silently!).
   - Right as the exception propagates outward, `finally:` still executes and appends the failed `Span` with its exact `duration_ms` and `status="error"`!
5. **`_ = sum(range(5000))`**: Naming the variable `_` tells readers *"I'm discarding the return value intentionally; I only want to time the work."*

### 1.2 Aggregating Metrics with Generator Expressions & `round(...)`
In `TraceCollector.summary()` and `main()` (`example_24.py`):
- **`sum(s.tokens for s in self.spans)`**: Loops lazily over `self.spans` and totals `.tokens` without allocating an intermediate list in memory.
- **`round(sum(s.cost_usd for s in self.spans), 6)`**: Binary floating-point math can produce `0.0001 + 0.0002 == 0.00030000000000000003`. `round(..., 6)` cleans up binary noise to 6 decimal places.
- **`sum(1 for r in eval_results if r["passed"])`**: Adds `1` for every dictionary whose `"passed"` value is truthy.
- **`f"{pass_rate:.2%}"`**: Automatically multiplies `2 / 3` (`0.66666...`) by `100` and formats `"66.67%"`.

### 1.3 Ordered Subsequence Matching with `iter()`
How do you check whether `["read_logs", "verify"]` ran **in order** inside `["read_logs", "read_metrics", "verify"]`, allowing extra diagnostic steps in between?
```python
it = iter(actual_tools)
in_order = all(req in it for req in required_tools)
```
Trace how Python executes this in `O(N)` time:
1. **`it = iter(actual_tools)`** creates a **forward-only iterator** starting before index `0`.
2. **`"read_logs" in it`** pulls items from `it` until it finds `"read_logs"` at index `0` and pauses right after it (`True`).
3. **`"verify" in it`** resumes from index `1` (`"read_metrics"` != `"verify"`), advances to index `2` (`"verify"` == `"verify"`), and returns `True`!
4. Now test the wrong order `actual = ["verify", "read_logs"]`:
   - `"read_logs" in it` consumes `"verify"` (index `0`) and `"read_logs"` (index `1`) -> returns `True`, leaving `it` exhausted at the end!
   - `"verify" in it` checks the remaining items (none left!) -> returns `False`! `all(...)` immediately returns `False`.

### 1.4 Ternary Zero-Division Guard & CI Gate Comparison (`exercise_24.py`)
When computing `pass_rate = passed / total`, an empty eval list (`total == 0`) would raise `ZeroDivisionError`! A single-line ternary expression prevents that crash:
```python
total = len(case_results)
passed = sum(1 for r in case_results if r["passed"])
pass_rate = (passed / total) if total > 0 else 0.0
```
And for the CI gate: `ci_pass = (total > 0) and (pass_rate >= min_pass_rate)`, rounded cleanly in the returned dictionary via `round(pass_rate, 4)`.

---

## Part 2: Agentic AI Concepts Explained Simply

### 2.1 Observability: OpenTelemetry-Style Traces & Spans
When a production agent runs across multiple specialists and MCP tools, you need to answer three questions for every user request:
1. **Where did latency go?** (`duration_ms` per span shows whether the LLM router took 900ms or an external DB took 4,200ms).
2. **Where did money go?** (`tokens` and `cost_usd` per span expose token hogs immediately).
3. **Which step failed?** (`status="error"` pins failures to `"mcp_read_logs"` vs `"verifier"`).

`TraceCollector(trace_id)` mirrors **OpenTelemetry / Langfuse / LangSmith**: one `trace_id` per request, wrapping every logical step inside `with tracer.span(...)` so timings and errors are captured automatically.

#### Example 1: Capturing Both Successful Spans and an Error Span
```python
from module_08_enterprise_multi_agent_evals.lessons.lesson_24_observability_traces_and_agent_evals.example_24 import (
    TraceCollector,
)

tracer = TraceCollector("trace-demo-01")
with tracer.span("route_intent", tokens=100, cost_usd=0.0001):
    pass

try:
    with tracer.span("mcp_read_logs", tokens=50, cost_usd=0.00005):
        raise ConnectionError("log service timeout")
except ConnectionError:
    pass

print("Summary:", tracer.summary())
print("Statuses:", [(s.name, s.status) for s in tracer.spans])
```
Output:
```text
Summary: {'trace_id': 'trace-demo-01', 'span_count': 2, 'total_tokens': 150, 'total_cost_usd': 0.00015}
Statuses: [('route_intent', 'ok'), ('mcp_read_logs', 'error')]
```

### 2.2 Automated Agent Evals: Trajectories & CI Scorecard Gates
The #1 production engineering question for agent builders is:
> *"Your agent works on 3 demos. How do you know a prompt edit or model upgrade didn't break it across 50 edge cases?"*

Why **exact-string matching** fails:
- `assert answer == "Checkout-api has a 14% 503 spike."` breaks as soon as a model writes `"A 14% 503 error rate was observed on checkout-api."`—even though both answers are completely correct!

Instead, production eval pipelines measure:
1. **Trajectory Accuracy (`score_trajectory`):** Did the agent invoke the required tools in a valid order (allowing extra safe lookups in between) without exceeding `max_steps`?
2. **Outcome & Groundedness:** Did it reach the right terminal state (`COMPLETED`, `PAUSED_FOR_APPROVAL`, `BLOCKED_GUARDRAIL`) with cited evidence?
3. **CI Scorecard Gate (`compute_eval_scorecard`):** Aggregates `total`, `passed`, `pass_rate`, and `ci_pass` (`pass_rate >= min_pass_rate`). If an edit drops `pass_rate` from `0.95` to `0.50` (`ci_pass: False`), CI blocks the merge automatically!

#### Example 2: Trajectory Evals & CI Scorecard Gate
```python
from module_08_enterprise_multi_agent_evals.lessons.lesson_24_observability_traces_and_agent_evals.example_24 import (
    run_eval_case,
)

cases = [
    run_eval_case("outage_triage", ["read_logs", "verify"], ["read_logs", "read_metrics", "verify"], max_steps=4),
    run_eval_case("wrong_order", ["read_logs", "verify"], ["verify", "read_logs"], max_steps=4),
    run_eval_case("loop_budget", ["read_logs"], ["read_logs", "read_logs", "read_logs"], max_steps=2),
]
passed = sum(1 for c in cases if c["passed"])
pass_rate = passed / len(cases)
print("Cases:", cases)
print(f"CI Gate (>= 0.60): {pass_rate >= 0.60} ({passed}/{len(cases)} = {pass_rate:.2%})")
```
Output:
```text
Cases: [{'case': 'outage_triage', 'passed': True, 'steps': 3}, {'case': 'wrong_order', 'passed': False, 'steps': 2}, {'case': 'loop_budget', 'passed': False, 'steps': 3}]
CI Gate (>= 0.60): False (1/3 = 33.33%)
```

---

## Practice: Run the Example & Exercise

1. Run the worked example to observe `@contextmanager` timing, `TraceCollector` spans, and the CI scorecard:
   ```bash
   python module_08_enterprise_multi_agent_evals/lessons/lesson_24_observability_traces_and_agent_evals/example_24.py
   ```
2. Open [exercise_24.py](exercise_24.py), implement `score_trajectory` and `compute_eval_scorecard` (following the inline `WHAT WE ARE BUILDING`, `WHY IT MATTERS`, and `HOW IT WORKS` notes), and verify all assertions pass:
   ```bash
   python module_08_enterprise_multi_agent_evals/lessons/lesson_24_observability_traces_and_agent_evals/exercise_24.py
   ```

---

## Common Pitfalls

1. **Omitting `try / finally` around `yield` in `@contextmanager`:** If the wrapped step throws an exception, code after `yield` never executes and the failed `Span` disappears from your trace!
2. **Swallowing exceptions inside `except Exception:` without bare `raise`:** Hides real bugs from callers and tests while falsely continuing execution.
3. **Using `set(required_tools) <= set(actual_tools)` for trajectory evals:** Sets ignore **order** (`["verify", "read_logs"]` would falsely pass!) and ignore duplicate-loop step counts (`len <= max_steps`).
4. **Dividing `passed / total` without checking `total > 0`:** Crashes with `ZeroDivisionError` on an empty eval suite.
5. **Relying on exact-string matches (`assert reply == "..."`) for LLM outputs:** Causes flaky CI failures on harmless wording changes; evaluate tool trajectories, outcomes, and groundedness instead.

### Quick Check Questions
1. Why is `try / finally:` essential around `yield` in `TraceCollector.span`? *(Answer: It guarantees the `Span` with `duration_ms` and `status="error"` is still recorded even if an exception occurs inside the `with` block.)*
2. What does bare `raise` inside `except Exception:` do? *(Answer: It re-throws the original exception with its original traceback after setting `status = "error"`.)*
3. Why does `all(req in it for req in required_tools)` with `it = iter(actual_tools)` enforce order while `set` does not? *(Answer: An iterator advances forward only, so once `"read_logs"` is matched past an earlier `"verify"`, `"verify"` cannot be matched again.)*
4. Why is `time.perf_counter()` preferred over `time.time()` for span timing? *(Answer: `perf_counter()` is high-resolution and monotonic, so system clock adjustments cannot distort elapsed durations.)*
5. Why do agent eval suites combine trajectory checks with a `min_pass_rate` CI gate instead of asserting exact output sentences? *(Answer: LLM phrasing varies slightly across runs, whereas valid tool order, step budgets, and `min_pass_rate` thresholds measure reliable behavior across many cases.)*
