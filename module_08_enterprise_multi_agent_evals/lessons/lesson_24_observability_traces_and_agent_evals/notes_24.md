# Lesson 24: Observability Trace Spans & Automated Agent Evals

---

## Part 1: Core Python — Custom Context Managers (`@contextmanager`), Timing & Subsequence Checks

### 1.1 Building Custom `with` Blocks (`contextlib.contextmanager`)
You already used `with open(...)` and `with asyncio.timeout(...)`. Using `@contextmanager`, you can turn any generator with a single `yield` into your own `with` block!

```python
import time
from contextlib import contextmanager
from typing import Iterator

@contextmanager
def measure_step(label: str) -> Iterator[None]:
    start = time.perf_counter()   # Runs BEFORE entering the `with` body
    try:
        yield                     # Pauses here while the `with` body executes!
    finally:
        # Runs ALWAYS on exit—even if an exception happened inside `with`!
        ms = (time.perf_counter() - start) * 1000
        print(f"{label}: {ms:.2f}ms")

with measure_step("db_lookup"):
    total = sum(range(10_000))
```
Notice why `try / finally:` is crucial: if code inside `with measure_step(...)` raises an error, `finally:` **still** records the failed span and duration!

### 1.2 Subsequence Trajectory Matching with `iter()`
How do you check in Python whether `["read_logs", "verify"]` appeared **in order** inside `["read_logs", "read_metrics", "verify"]` (allowing extra diagnostic steps in between)?
Use Python's `iter()` trick—it's 2 lines and `O(N)`:
```python
it = iter(actual_tools)
in_order = all(req in it for req in required_tools)
```
How it works: `req in it` consumes items from `it` **forward** until it finds `req`. The next check continues from where `it` stopped—so `["verify", "read_logs"]` fails (`False`) because `"read_logs"` was already passed!

---

## Part 2: Why This Matters in Agentic AI

When engineering teams interview Agentic AI candidates, the #1 production question is:
> *"Your agent works on 3 demos. How do you know a prompt or model upgrade didn't break it across 50 edge cases?"*

Production teams combine **Observability** + **Automated Evals**:
1. **Observability (OpenTelemetry / Langfuse / LangSmith Pattern):**
   - Every request creates a `TraceCollector(trace_id)` recording child `Span`s (`route_intent`, `mcp:read_logs`, `verifier`).
   - Each span tracks `duration_ms`, `tokens`, `cost_usd`, and `status` (`"ok"` vs `"error"`), giving instant visibility into slow tools and token hogs.
2. **Automated Agent Evals (CI Regression Gate):**
   - Exact-text assertions (`assert answer == "..."`) fail whenever an LLM rephrases a sentence.
   - Instead, eval suites score:
     - **Trajectory Accuracy:** Did the agent select the expected tools in valid order within `max_steps`?
     - **Outcome & Groundedness / LLM-as-a-Judge:** Did it hit the expected final status (`COMPLETED`, `PAUSED_FOR_APPROVAL`, `BLOCKED_GUARDRAIL`) with valid citations?
     - **CI Gate Threshold (`min_pass_rate`):** Block deployment if overall `pass_rate < 0.90` (or safety pass rate `< 1.0`).

---

## Part 3: Walkthrough of `example_24.py`

In [example_24.py](example_24.py):
1. **Part A (`Simple Context Manager Timer`):** Times a `sum(range(5000))` block using `with timed_block("sample_compute"):`.
2. **Part B (`TraceCollector` & CI Eval Scorecard):**
   - `TraceCollector.span(name, tokens, cost_usd)` wraps each step in `try / finally`, recording `Span` dataclasses and computing `total_tokens` and `total_cost_usd` in `.summary()`.
   - `run_eval_case(...)` runs 3 scenarios (`outage_triage`, `refund_flow`, `excessive_loop` where 4 calls exceed `max_steps=2`), producing `2/3 passed (66.67%)`.

---

## Part 4: Guide for `exercise_24.py`

In [exercise_24.py](exercise_24.py), implement two evaluation functions:

1. **`score_trajectory(required_tools, actual_tools, max_steps)`**
   - Return `False` if `len(actual_tools) > max_steps`.
   - Create `it = iter(actual_tools)` and return `all(req in it for req in required_tools)`.

2. **`compute_eval_scorecard(case_results, min_pass_rate=0.8)`**
   - `total = len(case_results)`
   - `passed = sum(1 for r in case_results if r["passed"])`
   - `pass_rate = (passed / total) if total > 0 else 0.0`
   - Return `{"total": total, "passed": passed, "pass_rate": round(pass_rate, 4), "ci_pass": pass_rate >= min_pass_rate}`.

Run both files:
```bash
python module_08_enterprise_multi_agent_evals/lessons/lesson_24_observability_traces_and_agent_evals/example_24.py
python module_08_enterprise_multi_agent_evals/lessons/lesson_24_observability_traces_and_agent_evals/exercise_24.py
```

---

## Common Pitfalls

1. **Omitting `try / finally` inside `@contextmanager`:** If the wrapped step raises an error, cleanup/timing after `yield` is skipped and the error span vanishes!
2. **Checking `set(required_tools) <= set(actual_tools)` for trajectories:** Sets ignore **order** (`verify` before `read_logs` would wrongly pass!) and ignore step budgets. Use the `iter()` subsequence check + `len <= max_steps`.
3. **Dividing by `total == 0` in scorecards:** Always guard empty test suites (`if total == 0: pass_rate = 0.0`).

### Quick Check Questions
1. Why is `try / finally:` essential around `yield` in a tracing `@contextmanager`? *(Answer: Guarantees the span's duration and `"error"` status are still recorded if an exception happens inside `with`.)*
2. Why does `all(req in it for req in required_tools)` (with `it = iter(actual_tools)`) check order while `set` does not? *(Answer: An iterator advances forward only, enforcing relative sequence order.)*
3. Why are trajectory and outcome evals more reliable than exact string matching for LLM agents? *(Answer: LLMs vary phrasing slightly across runs while still calling the right tools and reaching the right outcome.)*
