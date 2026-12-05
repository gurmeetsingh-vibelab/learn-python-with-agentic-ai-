"""Lesson 03 Exercise: Refactor an Agent Tool & Loop into Clean Functions.

WHAT YOU ARE BUILDING:
1. `format_observation(...)`: formats a clean `[Step N] tool => result` log string.
2. `run_triage_once(...)`: composes functions by calling the provided `tool_lookup_user_plan`
   helper function, capturing its `return` value, and classifying ticket priority (`P1`–`P3`).

HOW TO SOLVE:
1. Replace `raise NotImplementedError(...)` inside `format_observation` and `run_triage_once`.
2. Run this file to verify against the built-in `assert` self-checks:
       python module_01_python_agent_foundations/lessons/lesson_03_functions_and_the_agent_loop/exercise_03.py
"""


def tool_lookup_user_plan(email: str) -> str:
    """Return the subscription tier ('enterprise', 'pro', or 'free') for a user email."""
    plans = {
        "alice@acme.io": "enterprise",
        "bob@startup.dev": "pro",
    }
    # Method chaining left-to-right: `.strip()` removes outer spaces, `.lower()` lowercases text.
    # `.get(key, "free")` safely returns `"free"` if `email` is not in `plans`.
    return plans.get(email.strip().lower(), "free")


def format_observation(step: int, tool_name: str, result: str) -> str:
    """Format an observation log line as: '[Step <step>] <tool_name> => <result>'.

    Worked Example:
    - Input: `(1, "lookup_plan", "enterprise")`
    - Output: `"[Step 1] lookup_plan => enterprise"`

    Hint: Return a single f-string embedding `step`, `tool_name`, and `result`.
    """
    # TODO: Implement format_observation
    raise NotImplementedError("Implement format_observation()")


def run_triage_once(email: str, issue: str) -> str:
    """Look up the user's plan using `tool_lookup_user_plan(email)`, then classify priority.

    Worked Examples:
    - `("ALICE@acme.io ", "API Outage detected")` -> plan is `"enterprise"`, contains `"outage"` -> `"P1_ESCALATE: enterprise outage"`
    - `("alice@acme.io", "How do I export CSV?")` -> plan is `"enterprise"`, no outage -> `"P2_PRIORITY: enterprise support"`
    - `("bob@startup.dev", "Billing question")` -> plan is `"pro"` -> `"P3_STANDARD: pro support"`
    - `("new@user.com", "Help")` -> plan is `"free"` -> `"P3_STANDARD: free support"`

    Step-by-step hints:
    1. Call the helper function and store its return value: `plan = tool_lookup_user_plan(email)`.
    2. Check `if plan == "enterprise" and "outage" in issue.lower():` -> `"P1_ESCALATE: enterprise outage"`.
    3. `elif plan == "enterprise":` -> `"P2_PRIORITY: enterprise support"`.
    4. `else:` -> `f"P3_STANDARD: {plan} support"`.
    """
    # TODO: Implement run_triage_once
    raise NotImplementedError("Implement run_triage_once()")


def run_checks() -> None:
    """Run automated self-checks (do not modify these assertions)."""
    assert format_observation(1, "lookup_plan", "enterprise") == "[Step 1] lookup_plan => enterprise"
    assert run_triage_once("ALICE@acme.io ", "API Outage detected") == "P1_ESCALATE: enterprise outage"
    assert run_triage_once("alice@acme.io", "How do I export CSV?") == "P2_PRIORITY: enterprise support"
    assert run_triage_once("bob@startup.dev", "Billing question") == "P3_STANDARD: pro support"
    assert run_triage_once("new@user.com", "Help") == "P3_STANDARD: free support"
    print("All Lesson 03 checks passed!")


if __name__ == "__main__":
    run_checks()
