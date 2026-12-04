"""Lesson 01 Exercise: Build a Dynamic Agent Prompt & Budget Estimator.

Goal:
Practice cleaning text with `.strip()`, formatting multi-line text with f-strings
and `\n` newlines, checking empty strings, and using integer floor division (`//`).

How to solve:
1. Replace `raise NotImplementedError(...)` inside each function with your code
   (`NotImplementedError` is Python's standard placeholder error for unfinished tasks).
2. Run this file to verify your answers against the built-in `assert` self-checks:
       python module_01_python_agent_foundations/lessons/lesson_01_variables_prompts_and_state/exercise_01.py
"""


def build_agent_prompt(agent_role: str, user_query: str, max_steps: int, allow_tools: bool) -> str:
    """Return a clean 4-line prompt string (type hint `-> str` means it must return text).

    Worked Example:
    - Input: `agent_role="  Security Auditor  "`, `user_query="  Check S3 bucket policy \\n"`,
      `max_steps=3`, `allow_tools=True`
    - Expected output (notice NO trailing newline after the 4th line):
      Role: Security Auditor
      ToolsEnabled: True
      MaxSteps: 3
      Query: Check S3 bucket policy

    Step-by-step hints:
    1. Clean `agent_role` and `user_query` with `.strip()` (save into new variables!).
    2. Build and `return` a 4-line f-string separated by `\\n`.
    """
    # TODO: Replace NotImplementedError with your implementation
    raise NotImplementedError("Implement build_agent_prompt()")


def estimate_prompt_tokens(prompt_text: str) -> int:
    """Estimate token count using `len(prompt_text) // 4` (`-> int` means it returns a whole number).

    Worked Examples:
    - `""` or `"   "` -> `0` (empty or whitespace-only text has 0 tokens)
    - `"hi"` (length 2, `2 // 4 == 0`) -> `1` (non-empty text counts as at least 1 token)
    - `"a" * 40` (40 'a' characters, `40 // 4 == 10`) -> `10`

    Step-by-step hints:
    1. First check `if not prompt_text.strip(): return 0` (catches both `""` and `"   "`).
    2. Otherwise calculate `len(prompt_text) // 4` and wrap with `max(1, ...)`.
    """
    # TODO: Replace NotImplementedError with your implementation
    raise NotImplementedError("Implement estimate_prompt_tokens()")


def run_checks() -> None:
    """Self-test checks: `assert cond, msg` stops with `msg` if `cond` is False."""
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
    assert estimate_prompt_tokens("a" * 40) == 10   # `"a" * 40` repeats "a" 40 times
    print("All Lesson 01 checks passed!")


if __name__ == "__main__":
    run_checks()
