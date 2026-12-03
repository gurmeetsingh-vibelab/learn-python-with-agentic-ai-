"""Lesson 02 Exercise: Agent Confidence Gate & Bounded Retry Loop.

Goal:
Practice ordering `if / elif / else` branches carefully and tracking a step counter
with `break` inside a loop.

How to solve:
1. Complete `decide_action` and `count_steps_until_done`.
2. Run this file to verify:
       python module_01_python_agent_foundations/lessons/lesson_02_control_flow_and_agent_routing/exercise_02.py
"""


def decide_action(confidence: float, is_destructive: bool, user_approved: bool) -> str:
    """Return the agent's next decision according to these safety rules:

    1. If `is_destructive` is True and `user_approved` is False -> return "await_approval"
    2. Else if `confidence` >= 0.85 -> return "execute"
    3. Else if `confidence` >= 0.50 -> return "ask_clarification"
    4. Else -> return "escalate"

    Hint: Always check rule 1 FIRST! Even if confidence is 0.99, a destructive
    action without user approval must wait for approval.
    """
    # TODO: Implement the decision rules
    raise NotImplementedError("Implement decide_action()")


def count_steps_until_done(step_outcomes: list[str], max_steps: int) -> int:
    """Simulate an agent loop over `step_outcomes` (e.g. ["continue", "continue", "done"]).

    Step-by-step hints:
    1. Start `steps = 0`.
    2. Loop over each `outcome` in `step_outcomes`:
       - If `steps >= max_steps`, break out of the loop before running another step.
       - Add 1 to `steps` (`steps += 1`).
       - If `outcome == "done"`, break immediately.
    3. Return `steps`.
    """
    # TODO: Implement the bounded loop
    raise NotImplementedError("Implement count_steps_until_done()")


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    assert decide_action(0.95, True, False) == "await_approval"
    assert decide_action(0.95, True, True) == "execute"
    assert decide_action(0.85, False, False) == "execute"
    assert decide_action(0.70, False, False) == "ask_clarification"
    assert decide_action(0.30, False, False) == "escalate"

    assert count_steps_until_done(["continue", "done", "continue"], 5) == 2
    assert count_steps_until_done(["continue", "continue", "continue"], 2) == 2
    assert count_steps_until_done([], 4) == 0
    print("All Lesson 02 checks passed!")


if __name__ == "__main__":
    run_checks()
