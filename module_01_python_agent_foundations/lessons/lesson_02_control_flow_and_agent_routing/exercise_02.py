"""Lesson 02 Exercise: Agent Confidence Gate & Bounded Retry Loop.

Goal:
Practice ordering `if / elif / else` branches carefully (safety rules first!) and
looping over a `list[str]` with a `max_steps` guard and early `break`.

How to solve:
1. Replace `raise NotImplementedError(...)` inside `decide_action` and
   `count_steps_until_done` with your implementation.
2. Run this file to verify your work against the built-in `assert` checks:
       python module_01_python_agent_foundations/lessons/lesson_02_control_flow_and_agent_routing/exercise_02.py
"""


def decide_action(confidence: float, is_destructive: bool, user_approved: bool) -> str:
    """Return the agent's next decision (`-> str` means return a string):

    Safety & Confidence Rules (check strictly in this order!):
    1. If `is_destructive` is True and `user_approved` is False -> return "await_approval"
       (Tip: write `if is_destructive and not user_approved:`)
    2. Else if `confidence` >= 0.85 -> return "execute"
    3. Else if `confidence` >= 0.50 -> return "ask_clarification"
    4. Else -> return "escalate"

    Worked Examples:
    - `(0.95, True, False)`  -> `"await_approval"` (safety rule beats 0.95 confidence!)
    - `(0.95, True, True)`   -> `"execute"`
    - `(0.70, False, False)` -> `"ask_clarification"`
    """
    # TODO: Implement the decision rules
    raise NotImplementedError("Implement decide_action()")


def count_steps_until_done(step_outcomes: list[str], max_steps: int) -> int:
    """Simulate an agent loop over `step_outcomes: list[str]` (a list of strings).

    Worked Examples:
    - `(["continue", "done", "continue"], 5)` -> stops at index 1 ("done") -> returns `2`
    - `(["continue", "continue", "continue"], 2)` -> stops at `max_steps=2` -> returns `2`
    - `([], 4)` -> empty list runs 0 iterations -> returns `0`

    Step-by-step hints:
    1. Start `steps = 0`.
    2. Loop directly over the list: `for outcome in step_outcomes:`
       - Check `if steps >= max_steps: break` BEFORE running another step.
       - Increment `steps += 1`.
       - If `outcome == "done": break`
    3. `return steps`.
    """
    # TODO: Implement the bounded loop
    raise NotImplementedError("Implement count_steps_until_done()")


def run_checks() -> None:
    """Self-test checks: `assert` raises AssertionError if any condition is False."""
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
