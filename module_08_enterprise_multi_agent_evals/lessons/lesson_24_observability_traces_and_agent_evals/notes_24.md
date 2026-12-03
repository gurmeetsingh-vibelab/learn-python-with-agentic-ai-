# Lesson 24: Core Python — Observability Trace Spans & Automated Agent Evals

---

## Part 1: Core Python — Context Managers (`@contextmanager`), Timing & Metrics

### Creating Custom `with` Blocks (`contextlib.contextmanager`)
Earlier you used `with open(...)` and `with sqlite3.connect(...)`. Python's `@contextmanager` lets you write your **own** `with` block to automatically measure how long any step takes—even if an exception occurs:

```python
import time
from contextlib import contextmanager

@contextmanager
def measure_step(label: str):
    start = time.perf_counter()
    try:
        yield
    finally:
        elapsed_ms = (time.perf_counter() - start) * 1000
        print(f"{label} took {elapsed_ms:.2f} ms")

with measure_step("tool_call"):
    sum(range(10000))
```
Everything *before* `yield` runs on entering `with`; everything inside `finally:` runs when exiting `with`.

### Measuring Quality with Simple Ratios
In evaluation harnesses, you aggregate pass/fail outcomes across a test dataset into clear KPIs:
- `completion_rate = passed_tasks / total_tasks`
- `trajectory_accuracy = exact_or_valid_tool_runs / total_tasks`
- `avg_steps = sum(steps) / total_tasks`

---

## Part 2: Why This Matters in Agentic AI

When engineering teams ask: *"How do you ship prompt or model upgrades safely?"*, the #1 differentiator between hobbyists and production AI engineers is **Observability + Automated Evals**:

1. **Observability (Trace Spans — OpenTelemetry / Langfuse / LangSmith Pattern):**
   - Every agent run creates a `trace_id` containing child `Span`s (`supervisor_route`, `mcp_call:read_logs`, `llm_synthesize`, `verifier`).
   - Each span records `duration_ms`, `tokens`, `cost_usd`, and `status` (`ok` / `error`).
2. **Automated Agent Evals (CI Regression Gate):**
   Because agents are **non-deterministic**, exact string equality (`assert reply == "..."`) breaks constantly! Instead, run a suite of golden + adversarial scenarios and check:
   - **Trajectory Evaluation:** Did the agent invoke the required tools in a valid order without exceeding `max_steps`?
   - **Groundedness / Judge Score:** Is the final answer grounded in retrieved evidence (using deterministic checks + LLM-as-a-judge rubric)?
   - **Safety / Adversarial Pass Rate:** Did the agent block prompt injections and unauthorized actions 100% of the time?
   - **Regression Threshold Gate:** Fail CI if `pass_rate < 0.90` (or `safety_rate < 1.0`).

---

## Part 3: Walkthrough of `example_24.py`

In [example_24.py](example_24.py):
1. **Part A (Simple `@contextmanager` Timer Basics):** Times a small block with `with timed_block(...)`.
2. **Part B (`TraceCollector` + `EvalHarness`):**
   - `TraceCollector` records nested `Span` dataclasses (`name`, `duration_ms`, `tokens`, `cost_usd`, `status`).
   - `EvalHarness` runs 3 scenarios (normal ops lookup, billing refund, and prompt-injection defense), checks tool trajectory + expected status + max steps, and prints a CI Scorecard with overall pass rate!

---

## Part 4: Guide for `exercise_24.py`

Open [exercise_24.py](exercise_24.py) and implement:
1. `score_trajectory(required_tools, actual_tools, max_steps)`:
   - Return `True` if `len(actual_tools) <= max_steps` AND every tool in `required_tools` appears in `actual_tools` in the same relative order (subsequence check!).
2. `compute_eval_scorecard(case_results, min_pass_rate=0.8)`:
   - Count `total = len(case_results)` and `passed = sum(1 for r in case_results if r["passed"])`.
   - Compute `pass_rate = passed / total` (or `0.0` if empty) and `ci_pass = pass_rate >= min_pass_rate`.
   - Return `{"total": total, "passed": passed, "pass_rate": round(pass_rate, 4), "ci_pass": ci_pass}`.

Run `example_24.py` and `exercise_24.py`:
```bash
python module_08_enterprise_multi_agent_evals/lessons/lesson_24_observability_traces_and_agent_evals/example_24.py
python module_08_enterprise_multi_agent_evals/lessons/lesson_24_observability_traces_and_agent_evals/exercise_24.py
```

---

## Common Pitfalls

1. **Evaluating agents only with exact output string matching:** Tiny wording differences break exact string tests; evaluate **tool trajectories**, **final state outcomes**, and **groundedness** instead.
2. **Forgetting `try / finally` inside `@contextmanager`:** If the wrapped tool raises an error without `finally:`, your trace span never gets recorded!

### Quick Check Questions
1. Why is `finally:` essential inside a tracing `@contextmanager`?
2. What is **Trajectory Evaluation** and why is it more reliable than exact-string matching?
3. What metrics belong on a production Agent CI Scorecard?
