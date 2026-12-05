"""Lesson 24 Exercise: Implement Trajectory Scoring & Eval CI Scorecard.

THE BIG PICTURE
---------------
This is Step 3 of 3 in building the Enterprise Incident & FinOps Platform
(`project_enterprise_incident_finops_platform`):
- Step 1 (Lesson 22): Multi-agent supervisor routing & bounded handoffs.
- Step 2 (Lesson 23): Enterprise guardrails (PII redaction, injection, RBAC, budgets).
- Step 3 (Lesson 24): Span-level trace observability & CI trajectory evals (this file).

THE PROBLEM WE ARE SOLVING
--------------------------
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

import sys


def score_trajectory(required_tools: list[str], actual_tools: list[str], max_steps: int) -> bool:
    """Return True iff `len(actual_tools) <= max_steps` and every tool in `required_tools`
    appears in `actual_tools` in the same relative order.

    Worked Examples:
    - `required=["read_logs", "verify"]`, `actual=["read_logs", "read_metrics", "verify"]`, `max_steps=4`:
      - `len(actual)` is `3 <= 4`. `"read_logs" in it` consumes index 0; `"verify" in it` finds index 2 -> `True`!
    - `required=["read_logs", "verify"]`, `actual=["verify", "read_logs"]`, `max_steps=4`:
      - `"read_logs" in it` consumes past `"verify"`; `"verify" in it` finds nothing left -> `False`!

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
    `{"total": total, "passed": passed, "pass_rate": round(pass_rate, 4), "ci_pass": total > 0 and pass_rate >= min_pass_rate}`

    Worked Example:
    - Input: `[{"passed": True}, {"passed": True}, {"passed": False}]`, `min_pass_rate=0.6`
    - `total = 3`, `passed = 2`, `pass_rate = 0.666666...` -> `round(pass_rate, 4) == 0.6667`, `ci_pass = True`

    Step-by-step hints:
    1. `total = len(case_results)`
    2. `passed = sum(1 for r in case_results if r["passed"])`
    3. `pass_rate = (passed / total) if total > 0 else 0.0`  # Zero-division guard
    4. Return `{"total": total, "passed": passed, "pass_rate": round(pass_rate, 4), "ci_pass": total > 0 and pass_rate >= min_pass_rate}`
    """
    # TODO: Implement compute_eval_scorecard
    raise NotImplementedError("Implement compute_eval_scorecard()")


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    try:
        assert score_trajectory(["read_logs", "verify"], ["read_logs", "read_metrics", "verify"], max_steps=4) is True
        assert score_trajectory(["read_logs", "verify"], ["verify", "read_logs"], max_steps=4) is False
        assert score_trajectory(["read_logs"], ["read_logs", "extra"], max_steps=1) is False
        print("[PASS] score_trajectory() enforces tool order and max_steps")

        card_ok = compute_eval_scorecard([{"passed": True}, {"passed": True}, {"passed": False}], min_pass_rate=0.6)
        assert card_ok == {"total": 3, "passed": 2, "pass_rate": 0.6667, "ci_pass": True}
        card_fail = compute_eval_scorecard([{"passed": True}, {"passed": False}], min_pass_rate=0.8)
        assert card_fail == {"total": 2, "passed": 1, "pass_rate": 0.5, "ci_pass": False}
        print("[PASS] compute_eval_scorecard() computes pass_rate and CI gate")
    except NotImplementedError as exc:
        print(f"[TODO] {exc} — finish the TODOs in score_trajectory / compute_eval_scorecard and re-run.")
        sys.exit(1)
    except AssertionError as exc:
        print(f"[FAIL] Assertion failed: {exc}")
        sys.exit(1)
    print("All Lesson 24 checks passed!")


def live_demo() -> None:
    """Run a live CI trajectory eval demo once all checks pass."""
    print("\n--- LIVE SCENARIO DEMO ---")
    cases = [
        {"passed": score_trajectory(["read_logs", "verify"], ["read_logs", "read_metrics", "verify"], max_steps=4)},
        {"passed": score_trajectory(["lookup_order", "issue_refund"], ["lookup_order", "issue_refund"], max_steps=4)},
    ]
    print("CI Scorecard:", compute_eval_scorecard(cases, min_pass_rate=0.8))


def interactive_playground() -> None:
    """Let the learner test custom tool trajectories interactively."""
    print("\n--- INTERACTIVE PLAYGROUND (Enter for default, 'q' to quit) ---")
    print("Required: ['read_logs', 'verify'] | max_steps=4")
    while True:
        try:
            raw = input("Comma-separated actual tools: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting playground.")
            break
        if raw.lower() == "q":
            break
        tools = [t.strip() for t in raw.split(",") if t.strip()] if raw else ["read_logs", "verify"]
        print("  Passed:", score_trajectory(["read_logs", "verify"], tools, max_steps=4))


if __name__ == "__main__":
    run_checks()
    live_demo()
    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_playground()
