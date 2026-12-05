"""Lesson 02 Exercise: Agent Confidence Gate & Bounded Retry Loop.

THE BIG PICTURE:
This exercise builds the safety controls used in Step 2 of the **CLI Support Ticket
Triage Agent** (`project_cli_triage_agent/`).

THE PROBLEM WE ARE SOLVING:
Agents must never execute risky actions without approval, and must never loop infinitely.
You will implement:
1. `decide_action(...)`: enforces a human-approval gate on destructive actions and routes
   non-destructive actions by confidence score (`>= 0.85`, `>= 0.50`, `< 0.50`).
2. `count_steps_until_done(...)`: simulates an agent loop over a list of step outcomes,
   stopping early on `"done"` or when `max_steps` is reached.

HOW TO SOLVE:
1. Replace `raise NotImplementedError(...)` inside both functions with your code.
2. Run this file to verify against the built-in self-checks:
       python module_01_python_agent_foundations/lessons/lesson_02_control_flow_and_agent_routing/exercise_02.py
"""

import sys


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


def run_live_demo() -> None:
    """Run a live triage safety-gate scenario using the learner's completed functions."""
    print("\n=== LIVE SCENARIO DEMO (Lesson 02) ===")
    decision = decide_action(0.92, is_destructive=True, user_approved=False)
    steps = count_steps_until_done(["continue", "done", "continue"], max_steps=4)
    print(f"Refund action (destructive, unapproved) -> decision={decision}")
    print(f"Diagnostic loop stopped after {steps} steps.")


def interactive_playground() -> None:
    """Let the learner test confidence routing interactively once all checks pass."""
    print("\n=== INTERACTIVE PLAYGROUND ===")
    print("Test decide_action() with custom confidence (Enter for 0.88, 'q' to quit).")
    while True:
        try:
            raw = input("\nConfidence 0.0-1.0 [default: 0.88]: ")
            if raw.strip().lower() == "q":
                break
            conf = float(raw) if raw.strip() else 0.88
            destructive = input("Is destructive? (y/n) [default: n]: ").strip().lower() == "y"
            approved = input("User approved? (y/n) [default: n]: ").strip().lower() == "y"
        except (EOFError, KeyboardInterrupt):
            print("\nExiting playground.")
            break
        except ValueError:
            print("Please enter a valid number like 0.85.")
            continue
        print(f"-> decide_action({conf}, {destructive}, {approved}) = {decide_action(conf, destructive, approved)!r}")


def run_checks() -> None:
    """Run automated self-checks with friendly [PASS] / [FAIL] / [TODO] output."""
    checks = [
        ("destructive unapproved -> await_approval", lambda: decide_action(0.95, True, False), "await_approval"),
        ("destructive approved -> execute", lambda: decide_action(0.95, True, True), "execute"),
        ("high confidence -> execute", lambda: decide_action(0.85, False, False), "execute"),
        ("medium confidence -> ask_clarification", lambda: decide_action(0.70, False, False), "ask_clarification"),
        ("low confidence -> escalate", lambda: decide_action(0.30, False, False), "escalate"),
        ("stops early on 'done' at step 2", lambda: count_steps_until_done(["continue", "done", "continue"], 5), 2),
        ("respects max_steps=2 cap", lambda: count_steps_until_done(["continue", "continue", "continue"], 2), 2),
        ("empty outcomes -> 0 steps", lambda: count_steps_until_done([], 4), 0),
    ]

    all_passed = True
    for label, fn, expected in checks:
        try:
            actual = fn()
        except NotImplementedError as exc:
            print(f"[TODO] {label}: {exc}")
            sys.exit(1)
        if actual == expected:
            print(f"[PASS] {label}")
        else:
            print(f"[FAIL] {label}\n  Expected: {expected!r}\n  Got:      {actual!r}")
            all_passed = False

    if not all_passed:
        sys.exit(1)
    print("\nAll Lesson 02 checks passed!")


if __name__ == "__main__":
    run_checks()
    run_live_demo()
    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_playground()
