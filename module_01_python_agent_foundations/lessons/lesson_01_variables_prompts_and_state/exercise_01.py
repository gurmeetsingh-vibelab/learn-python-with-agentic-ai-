"""Lesson 01 Exercise: Build a Dynamic Agent Prompt & Budget Estimator.

WHAT YOU ARE BUILDING:
Two small foundational functions used by every AI agent runtime:
1. `build_agent_prompt(...)`: cleans messy inputs and builds a formatted 4-line prompt.
2. `estimate_prompt_tokens(...)`: estimates token count safely (handling empty text edge cases).

HOW THE TESTS WORK:
`run_checks()` uses Python's `assert <condition>, <error_message>` statement.
If your function returns the right result, `assert` silently passes. If not, Python stops
and prints your actual output vs. the expected output.

HOW TO SOLVE:
1. Replace `raise NotImplementedError(...)` inside both functions with your code.
2. Run this file until you see `All Lesson 01 checks passed!`:
       python module_01_python_agent_foundations/lessons/lesson_01_variables_prompts_and_state/exercise_01.py
"""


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


def run_checks() -> None:
    """Run automated self-checks (do not modify these assertions)."""
    prompt = build_agent_prompt("  Security Auditor  ", "  Check S3 bucket policy \n", 3, True)
    expected = (
        "Role: Security Auditor\n"
        "ToolsEnabled: True\n"
        "MaxSteps: 3\n"
        "Query: Check S3 bucket policy"
    )
    assert prompt == expected, f"Expected:\n{expected}\n\nGot:\n{prompt}"
    assert estimate_prompt_tokens("") == 0
    assert estimate_prompt_tokens("   ") == 0
    assert estimate_prompt_tokens("hi") == 1
    assert estimate_prompt_tokens("a" * 40) == 10
    print("All Lesson 01 checks passed!")


if __name__ == "__main__":
    run_checks()
