"""Lesson 03 Exercise: Refactor an Agent Tool & Loop into Clean Functions.

Goal:
Practice calling a helper function (`tool_lookup_user_plan`) from inside another
function, capturing its `return` value, and combining `if / elif / else` with
method chaining (`.lower()`).

How to solve:
1. Replace `raise NotImplementedError(...)` inside `format_observation` and
   `run_triage_once` with your implementation.
2. Run this file to verify against the built-in `assert` self-checks:
       python module_01_python_agent_foundations/lessons/lesson_03_functions_and_the_agent_loop/exercise_03.py
"""


def tool_lookup_user_plan(email: str) -> str:
    """Return the subscription tier ('enterprise', 'pro', or 'free') for a user email."""
    plans = {
        "alice@acme.io": "enterprise",
        "bob@startup.dev": "pro",
    }
    # Method chaining: `.strip()` removes extra spaces, then `.lower()` normalizes case.
    # `.get(key, "free")` returns `"free"` safely if the email is not in `plans`.
    return plans.get(email.strip().lower(), "free")


def format_observation(step: int, tool_name: str, result: str) -> str:
    """Format an observation log line as: '[Step <step>] <tool_name> => <result>'.

    Worked Example:
    - `format_observation(1, "lookup_plan", "enterprise")` -> `"[Step 1] lookup_plan => enterprise"`

    Hint: Return a single f-string using `step`, `tool_name`, and `result`.
    """
    # TODO: Implement format_observation
    raise NotImplementedError("Implement format_observation()")


def run_triage_once(email: str, issue: str) -> str:
    """Look up the user's plan using `tool_lookup_user_plan`, then classify priority.

    Worked Examples:
    - `("ALICE@acme.io ", "API Outage detected")` -> plan is `"enterprise"`, contains `"outage"` -> `"P1_ESCALATE: enterprise outage"`
    - `("alice@acme.io", "How do I export CSV?")` -> plan is `"enterprise"`, no outage -> `"P2_PRIORITY: enterprise support"`
    - `("bob@startup.dev", "Billing question")` -> plan is `"pro"` -> `"P3_STANDARD: pro support"`

    Step-by-step hints:
    1. Call the helper function and save its return value: `plan = tool_lookup_user_plan(email)`.
    2. Check `if plan == "enterprise" and "outage" in issue.lower():` -> `"P1_ESCALATE: enterprise outage"`.
    3. `elif plan == "enterprise":` -> `"P2_PRIORITY: enterprise support"`.
    4. `else:` -> `f"P3_STANDARD: {plan} support"`.
    """
    # TODO: Implement run_triage_once
    raise NotImplementedError("Implement run_triage_once()")


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    assert format_observation(1, "lookup_plan", "enterprise") == "[Step 1] lookup_plan => enterprise"
    assert run_triage_once("ALICE@acme.io ", "API Outage detected") == "P1_ESCALATE: enterprise outage"
    assert run_triage_once("alice@acme.io", "How do I export CSV?") == "P2_PRIORITY: enterprise support"
    assert run_triage_once("bob@startup.dev", "Billing question") == "P3_STANDARD: pro support"
    assert run_triage_once("new@user.com", "Help") == "P3_STANDARD: free support"
    print("All Lesson 03 checks passed!")


if __name__ == "__main__":
    run_checks()
