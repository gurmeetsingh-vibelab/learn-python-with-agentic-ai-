"""Lesson 03 Exercise: Refactor an Agent Tool & Loop into Clean Functions.

THE BIG PICTURE:
This exercise builds the modular observation-formatting and function-composition skills
used in Step 3 of the **CLI Support Ticket Triage Agent** (`project_cli_triage_agent/`).

THE PROBLEM WE ARE SOLVING:
Agents call helper tools, format structured step logs, and combine tool outputs into
deterministic priority decisions. You will implement:
1. `format_observation(...)`: formats a clean `[Step N] tool => result` log string.
2. `run_triage_once(...)`: calls `tool_lookup_user_plan`, captures its `return` value,
   and classifies ticket priority (`P1`–`P3`).

HOW TO SOLVE:
1. Replace `raise NotImplementedError(...)` inside `format_observation` and `run_triage_once`.
2. Run this file to verify against the built-in self-checks:
       python module_01_python_agent_foundations/lessons/lesson_03_functions_and_the_agent_loop/exercise_03.py
"""

import sys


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


def run_live_demo() -> None:
    """Run a live triage scenario using the learner's completed functions."""
    print("\n=== LIVE SCENARIO DEMO (Lesson 03) ===")
    plan = tool_lookup_user_plan("alice@acme.io")
    print(format_observation(1, "lookup_user_plan", plan))
    print(f"Triage decision -> {run_triage_once('alice@acme.io', 'Checkout API outage')}")


def interactive_playground() -> None:
    """Let the learner test their triage functions interactively once all checks pass."""
    print("\n=== INTERACTIVE PLAYGROUND ===")
    print("Try emails like alice@acme.io or bob@startup.dev (Enter for default, 'q' to quit).")
    while True:
        try:
            email = input("\nCustomer email [default: 'alice@acme.io']: ")
            if email.strip().lower() == "q":
                break
            if not email.strip():
                email = "alice@acme.io"
                
            issue = input("Issue [default: 'Production outage on checkout']: ")
            if issue.strip().lower() == "q":
                break
            if not issue.strip():
                issue = "Production outage on checkout"
        except (EOFError, KeyboardInterrupt):
            print("\nExiting playground.")
            break
        print(format_observation(1, "lookup_user_plan", tool_lookup_user_plan(email)))
        print(f"Result -> {run_triage_once(email, issue)}")

def run_checks() -> None:
    """Run automated self-checks with friendly [PASS] / [FAIL] / [TODO] output."""
    checks = [
        ("format_observation formats step log",
         lambda: format_observation(1, "lookup_plan", "enterprise"),
         "[Step 1] lookup_plan => enterprise"),
        ("enterprise + outage -> P1_ESCALATE",
         lambda: run_triage_once("ALICE@acme.io ", "API Outage detected"),
         "P1_ESCALATE: enterprise outage"),
        ("enterprise + non-outage -> P2_PRIORITY",
         lambda: run_triage_once("alice@acme.io", "How do I export CSV?"),
         "P2_PRIORITY: enterprise support"),
        ("pro user -> P3_STANDARD",
         lambda: run_triage_once("bob@startup.dev", "Billing question"),
         "P3_STANDARD: pro support"),
        ("unknown user -> P3_STANDARD: free support",
         lambda: run_triage_once("new@user.com", "Help"),
         "P3_STANDARD: free support"),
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
    print("\nAll Lesson 03 checks passed!")


if __name__ == "__main__":
    run_checks()
    run_live_demo()
    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_playground()
