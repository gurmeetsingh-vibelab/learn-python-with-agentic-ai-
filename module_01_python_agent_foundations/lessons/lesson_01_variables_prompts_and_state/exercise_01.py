"""Lesson 01 Exercise: Build a Dynamic Agent Prompt & Budget Estimator.

THE BIG PICTURE:
This exercise builds the exact prompt-cleaning and token-budget primitives used in Step 1
of the **CLI Support Ticket Triage Agent** (`project_cli_triage_agent/`).

THE PROBLEM WE ARE SOLVING:
Raw user inputs arrive with leading/trailing spaces and newlines, and empty inputs must
never cause negative or inflated token counts. You will implement:
1. `build_agent_prompt(...)`: cleans messy inputs and builds a formatted 4-line prompt.
2. `estimate_prompt_tokens(...)`: estimates token count safely (handling empty text edge cases).

HOW TO SOLVE:
1. Replace `raise NotImplementedError(...)` inside both functions with your code.
2. Run this file until you see `All Lesson 01 checks passed!`:
       python module_01_python_agent_foundations/lessons/lesson_01_variables_prompts_and_state/exercise_01.py
"""

import sys


def build_agent_prompt(agent_role: str, user_query: str, max_steps: int, allow_tools: bool) -> str:
    """Return a clean 4-line prompt string (`-> str` means it must return text).

    Syntax & Requirements:
    - `agent_role` and `user_query` may have extra spaces or `\\n` newlines at the ends.
      Clean both with `.strip()` and store the cleaned strings in new variables.
    - Return a 4-line string joined by `\\n` (with NO trailing `\\n` after the 4th line):
      Role: <clean_role>
      ToolsEnabled: <allow_tools>
      MaxSteps: <max_steps>
      Query: <clean_query>

    Worked Example:
    - Input: `("  Security Auditor  ", "  Check S3 bucket policy \\n", 3, True)`
    - Output:
      "Role: Security Auditor\\nToolsEnabled: True\\nMaxSteps: 3\\nQuery: Check S3 bucket policy"
    """
    # TODO: Replace NotImplementedError with your implementation
    raise NotImplementedError("Implement build_agent_prompt()")


def estimate_prompt_tokens(prompt_text: str) -> int:
    """Estimate token count using `len(prompt_text) // 4` (`-> int` means return a whole number).

    Why `max(1, ...)` and `.strip()`?
    - Empty (`""`) or whitespace-only (`"   "`) prompts contain no real words -> return `0`.
    - Very short non-empty prompts like `"hi"` have `len("hi") // 4 == 0`, yet still cost
      at least `1` token -> `max(1, len(prompt_text) // 4)` guarantees minimum `1`.

    Worked Examples:
    - `""` or `"   "` -> `0`
    - `"hi"`          -> `1`
    - `"a" * 40`      -> `10`  (Note: `"a" * 40` repeats `"a"` 40 times -> length 40)
    """
    # TODO: Replace NotImplementedError with your implementation
    raise NotImplementedError("Implement estimate_prompt_tokens()")


def run_live_demo() -> None:
    """Run a live triage scenario using the learner's completed functions."""
    print("\n=== LIVE SCENARIO DEMO (Lesson 01) ===")
    prompt = build_agent_prompt("  Support Triage Agent  ", "  checkout-api 503 outage for cto@globex.com \n", 4, True)
    tokens = estimate_prompt_tokens(prompt)
    print(prompt)
    print(f"Estimated tokens: {tokens}")


def interactive_playground() -> None:
    """Let the learner test their functions interactively once all checks pass."""
    print("\n=== INTERACTIVE PLAYGROUND ===")
    print("Test your functions with custom tickets (Enter for default, 'q' to quit).")
    while True:
        try:
            query = input("\nEnter a support ticket [default: '  Double charge on invoice #42  ']: ")
            if query.strip().lower() == "q":
                break
            if not query.strip():
                query = "  Double charge on invoice #42  "
        except (EOFError, KeyboardInterrupt):
            print("\nExiting playground.")
            break
        prompt = build_agent_prompt("Support Triage Agent", query, 4, True)
        print(f"\n{prompt}\nEstimated tokens: {estimate_prompt_tokens(prompt)}")


def run_checks() -> None:
    """Run automated self-checks with friendly [PASS] / [FAIL] / [TODO] output."""
    expected_prompt = (
        "Role: Security Auditor\n"
        "ToolsEnabled: True\n"
        "MaxSteps: 3\n"
        "Query: Check S3 bucket policy"
    )
    checks = [
        ("build_agent_prompt cleans & formats 4 lines",
         lambda: build_agent_prompt("  Security Auditor  ", "  Check S3 bucket policy \n", 3, True),
         expected_prompt),
        ("estimate_prompt_tokens('') == 0", lambda: estimate_prompt_tokens(""), 0),
        ("estimate_prompt_tokens('   ') == 0", lambda: estimate_prompt_tokens("   "), 0),
        ("estimate_prompt_tokens('hi') == 1", lambda: estimate_prompt_tokens("hi"), 1),
        ("estimate_prompt_tokens('a' * 40) == 10", lambda: estimate_prompt_tokens("a" * 40), 10),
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
    print("\nAll Lesson 01 checks passed!")


if __name__ == "__main__":
    run_checks()
    run_live_demo()
    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_playground()
