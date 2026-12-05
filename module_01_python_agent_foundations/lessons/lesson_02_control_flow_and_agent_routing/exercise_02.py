"""Lesson 02 Exercise: Agent Confidence Gate & Bounded Retry Loop.

WHAT YOU ARE BUILDING:
Two core safety controls used in production AI agents:
1. `decide_action(...)`: enforces a human-approval gate on destructive actions and routes
   non-destructive actions by confidence score (`>= 0.85`, `>= 0.50`, `< 0.50`).
2. `count_steps_until_done(...)`: simulates an agent loop over a list of step outcomes,
   stopping early on `"done"` or when `max_steps` is reached.

HOW TO SOLVE:
1. Replace `raise NotImplementedError(...)` inside both functions with your code.
2. Run this file to verify against the built-in `assert` self-checks:
       python module_01_python_agent_foundations/lessons/lesson_02_control_flow_and_agent_routing/exercise_02.py
"""


def decide_action(confidence: float, is_destructive: bool, user_approved: bool) -> str:
    """Return the agent's next decision (`-> str` means return a text string).

    Rules (check in this EXACT order — branch priority matters!):
    1. If `is_destructive` is True AND `user_approved` is False -> return `"await_approval"`
       (Python tip: write `if is_destructive and not user_approved:`)
    2. Else if `confidence >= 0.85` -> return `"execute"`
    3. Else if `confidence >= 0.50` -> return `"ask_clarification"`
    4. Else -> return `"escalate"`

    Worked Examples:
    - `(0.95, True, False)`  -> `"await_approval"` (safety beats high confidence!)
    - `(0.95, True, True)`   -> `"execute"`        (destructive, but user approved)
    - `(0.70, False, False)` -> `"ask_clarification"`
    - `(0.30, False, False)` -> `"escalate"`
    """
    # TODO: Implement the decision rules
    raise NotImplementedError("Implement decide_action()")


def count_steps_until_done(step_outcomes: list[str], max_steps: int) -> int:
    """Count executed steps over `step_outcomes: list[str]` (a list of strings) up to `max_steps`.

    Worked Examples:
    - `(["continue", "done", "continue"], 5)` -> step 1: "continue", step 2: "done" -> `break` -> `2`
    - `(["continue", "continue", "continue"], 2)` -> hits `max_steps=2` -> `2`
    - `([], 4)` -> empty list runs 0 iterations -> `0`

    Step-by-step hints:
    1. Start `steps = 0`.
    2. Loop directly over the list: `for outcome in step_outcomes:`
       - First check `if steps >= max_steps: break` (never exceed the step budget!).
       - Increment `steps += 1`.
       - Check `if outcome == "done": break` (goal reached -> stop early!).
    3. `return steps`.
    """
    # TODO: Implement the bounded loop
    raise NotImplementedError("Implement count_steps_until_done()")


def run_checks() -> None:
    """Run automated self-checks (do not modify these assertions)."""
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
