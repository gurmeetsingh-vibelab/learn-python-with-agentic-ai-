"""Lesson 01 Exercise: Build a Dynamic Agent Prompt & Budget Estimator.

Goal:
Practice cleaning text with `.strip()`, formatting multi-line text with f-strings,
and doing simple integer division (`//`).

How to solve:
1. Replace `raise NotImplementedError(...)` inside each function with your code.
2. Run this file to verify your answers against the built-in self-checks:
       python module_01_python_agent_foundations/lessons/lesson_01_variables_prompts_and_state/exercise_01.py
"""


def build_agent_prompt(agent_role: str, user_query: str, max_steps: int, allow_tools: bool) -> str:
    """Return a clean 4-line prompt string.

    Step-by-step hints:
    1. Strip leading/trailing whitespace from `agent_role` and `user_query` using `.strip()`.
    2. Use an f-string with `\\n` line breaks to return exactly:
       Role: <clean_role>
       ToolsEnabled: <allow_tools>
       MaxSteps: <max_steps>
       Query: <clean_query>
    """
    # TODO: Replace NotImplementedError with your implementation
    raise NotImplementedError("Implement build_agent_prompt()")


def estimate_prompt_tokens(prompt_text: str) -> int:
    """Estimate token count using `len(prompt_text) // 4`.

    Step-by-step hints:
    1. First check if `prompt_text.strip() == ""` (meaning empty or only spaces). If so, return 0.
    2. Otherwise, calculate `len(prompt_text) // 4`.
    3. Use `max(1, len(prompt_text) // 4)` so short non-empty prompts like "hi" return at least 1.
    """
    # TODO: Replace NotImplementedError with your implementation
    raise NotImplementedError("Implement estimate_prompt_tokens()")


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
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
