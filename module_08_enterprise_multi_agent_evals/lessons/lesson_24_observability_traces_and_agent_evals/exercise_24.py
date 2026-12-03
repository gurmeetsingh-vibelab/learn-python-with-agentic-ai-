"""Lesson 24 Exercise: Implement Trajectory Scoring & Eval CI Scorecard.

Goal:
Practice subsequence trajectory evaluation (checking required tools ran in order
within `max_steps`) and computing a CI pass/fail scorecard.

How to solve:
1. Complete `score_trajectory` and `compute_eval_scorecard`.
2. Run this file to verify:
       python module_08_enterprise_multi_agent_evals/lessons/lesson_24_observability_traces_and_agent_evals/exercise_24.py
"""


def score_trajectory(required_tools: list[str], actual_tools: list[str], max_steps: int) -> bool:
    """Return True iff `len(actual_tools) <= max_steps` and every tool in `required_tools`
    appears in `actual_tools` in the same relative order.

    Hint:
    ```python
    if len(actual_tools) > max_steps:
        return False
    it = iter(actual_tools)
    return all(req in it for req in required_tools)
    ```
    """
    # TODO: Implement score_trajectory
    raise NotImplementedError("Implement score_trajectory()")


def compute_eval_scorecard(case_results: list[dict[str, object]], min_pass_rate: float = 0.8) -> dict[str, object]:
    """Compute summary metrics across eval cases.

    Return:
    {"total": total, "passed": passed, "pass_rate": round(pass_rate, 4), "ci_pass": pass_rate >= min_pass_rate}
    (If `case_results` is empty, `pass_rate = 0.0` and `ci_pass = False`.)
    """
    # TODO: Implement compute_eval_scorecard
    raise NotImplementedError("Implement compute_eval_scorecard()")


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    assert score_trajectory(["read_logs", "verify"], ["read_logs", "read_metrics", "verify"], max_steps=4) is True
    assert score_trajectory(["read_logs", "verify"], ["verify", "read_logs"], max_steps=4) is False
    assert score_trajectory(["read_logs"], ["read_logs", "extra"], max_steps=1) is False

    card_ok = compute_eval_scorecard([{"passed": True}, {"passed": True}, {"passed": False}], min_pass_rate=0.6)
    assert card_ok == {"total": 3, "passed": 2, "pass_rate": 0.6667, "ci_pass": True}

    card_fail = compute_eval_scorecard([{"passed": True}, {"passed": False}], min_pass_rate=0.8)
    assert card_fail == {"total": 2, "passed": 1, "pass_rate": 0.5, "ci_pass": False}
    print("All Lesson 24 checks passed!")


if __name__ == "__main__":
    run_checks()
