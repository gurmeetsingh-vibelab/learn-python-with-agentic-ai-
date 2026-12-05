"""Lesson 24 Exercise: Implement Trajectory Scoring & Eval CI Scorecard.

WHAT WE ARE BUILDING
--------------------
Two core evaluation functions for automated agent CI pipelines:
1. `score_trajectory`: Verifies that required tools ran in relative order within `max_steps`.
2. `compute_eval_scorecard`: Aggregates `total`, `passed`, rounded `pass_rate`, and
   `ci_pass` with a zero-division guard for empty eval suites.

WHY IT MATTERS
--------------
Exact-string assertions (`assert reply == "..."`) break whenever an LLM rephrases a
valid answer. Scoring tool trajectories and gating merges on `pass_rate >= min_pass_rate`
gives reliable, regression-proof CI feedback.

HOW IT WORKS
------------
1. `score_trajectory` checks `len(actual_tools) <= max_steps` and then uses
   `it = iter(actual_tools)` + `all(req in it for req in required_tools)` so order is
   enforced while extra intermediate lookups are allowed.
2. `compute_eval_scorecard` counts `passed` with `sum(1 for r in case_results if r["passed"])`,
   guards `total == 0` with a ternary expression, and rounds `pass_rate` to 4 decimals.

How to solve:
1. Replace `raise NotImplementedError(...)` inside `score_trajectory` and
   `compute_eval_scorecard` with your implementation.
2. Run this file to verify:
       python module_08_enterprise_multi_agent_evals/lessons/lesson_24_observability_traces_and_agent_evals/exercise_24.py
"""


def score_trajectory(required_tools: list[str], actual_tools: list[str], max_steps: int) -> bool:
    """Return True iff `len(actual_tools) <= max_steps` and every tool in `required_tools`
    appears in `actual_tools` in the same relative order.

    Worked Examples:
    - `required=["read_logs", "verify"]`, `actual=["read_logs", "read_metrics", "verify"]`, `max_steps=4`:
      - `len(actual)` is `3 <= 4`.
      - `"read_logs" in it` consumes index 0; `"verify" in it` continues forward and finds index 2 -> `True`!
    - `required=["read_logs", "verify"]`, `actual=["verify", "read_logs"]`, `max_steps=4`:
      - `"read_logs" in it` consumes past `"verify"` to index 1; `"verify" in it` finds nothing left -> `False`!

    Step-by-step hints:
    ```python
    if len(actual_tools) > max_steps:
        return False
    it = iter(actual_tools)  # Forward-only cursor preserves relative tool order
    return all(req in it for req in required_tools)
    ```
    """
    # TODO: Implement score_trajectory
    raise NotImplementedError("Implement score_trajectory()")


def compute_eval_scorecard(case_results: list[dict[str, object]], min_pass_rate: float = 0.8) -> dict[str, object]:
    """Compute summary metrics across eval cases.

    Return:
    `{"total": total, "passed": passed, "pass_rate": round(pass_rate, 4), "ci_pass": pass_rate >= min_pass_rate}`
    (If `case_results` is empty, `pass_rate = 0.0` and `ci_pass = False`.)

    Worked Example:
    - Input: `[{"passed": True}, {"passed": True}, {"passed": False}]`, `min_pass_rate=0.6`
    - `total = 3`, `passed = 2`, `pass_rate = 2 / 3 = 0.666666...` -> `round(pass_rate, 4) == 0.6667`
    - `0.666666... >= 0.6` -> `ci_pass = True`
    - Output: `{"total": 3, "passed": 2, "pass_rate": 0.6667, "ci_pass": True}`

    Step-by-step hints:
    1. `total = len(case_results)`
    2. `passed = sum(1 for r in case_results if r["passed"])`
    3. Guard against zero division: `pass_rate = (passed / total) if total > 0 else 0.0`
    4. Return `{"total": total, "passed": passed, "pass_rate": round(pass_rate, 4), "ci_pass": total > 0 and pass_rate >= min_pass_rate}`
       (note: if `min_pass_rate > 0`, `pass_rate >= min_pass_rate` is already `False` when `total == 0`).
    """
    # TODO: Implement compute_eval_scorecard
    raise NotImplementedError("Implement compute_eval_scorecard()")


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    # Subsequence order allows extra intermediate diagnostic steps when total <= max_steps
    assert score_trajectory(["read_logs", "verify"], ["read_logs", "read_metrics", "verify"], max_steps=4) is True
    # Wrong order ("verify" before "read_logs") must fail
    assert score_trajectory(["read_logs", "verify"], ["verify", "read_logs"], max_steps=4) is False
    # Exceeding step budget (`len == 2 > max_steps == 1`) must fail even if required tool ran
    assert score_trajectory(["read_logs"], ["read_logs", "extra"], max_steps=1) is False

    # Scorecard checks rounding to 4 decimals and comparing pass_rate against min_pass_rate
    card_ok = compute_eval_scorecard([{"passed": True}, {"passed": True}, {"passed": False}], min_pass_rate=0.6)
    assert card_ok == {"total": 3, "passed": 2, "pass_rate": 0.6667, "ci_pass": True}

    card_fail = compute_eval_scorecard([{"passed": True}, {"passed": False}], min_pass_rate=0.8)
    assert card_fail == {"total": 2, "passed": 1, "pass_rate": 0.5, "ci_pass": False}
    print("All Lesson 24 checks passed!")


if __name__ == "__main__":
    run_checks()
