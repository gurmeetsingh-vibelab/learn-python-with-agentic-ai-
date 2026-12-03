"""Lesson 10 Exercise: Build Typed Dataclasses for Agent Results & Sessions.

Goal:
Practice creating `@dataclass` models, using `field(default_factory=list)`,
and writing clean methods using `self`.

How to solve:
1. Complete `ToolResult` and `AgentSession`.
2. Run this file to verify:
       python module_04_oop_typing_and_contracts/lessons/lesson_10_classes_dataclasses_and_agent_state/exercise_10.py
"""

from dataclasses import dataclass, field


@dataclass
class ToolResult:
    """Represents the output of one tool execution.

    Required fields:
    - tool_name: str
    - ok: bool
    - output: str
    """

    # TODO: Add the 3 typed fields above (remove `pass` once added)
    pass


@dataclass
class AgentSession:
    """Tracks one agent run's goal, step budget, and collected ToolResults.

    Required fields:
    - goal: str
    - max_steps: int = 5
    - steps_used: int = 0
    - results: list[ToolResult] = field(default_factory=list)
    """

    goal: str
    max_steps: int = 5
    steps_used: int = 0
    results: list[ToolResult] = field(default_factory=list)

    def add_result(self, result: ToolResult) -> None:
        """Append `result` to `self.results` and increment `self.steps_used` by 1."""
        # TODO: Implement add_result
        raise NotImplementedError("Implement add_result()")

    def remaining_steps(self) -> int:
        """Return remaining steps (`max(0, self.max_steps - self.steps_used)`)."""
        # TODO: Implement remaining_steps
        raise NotImplementedError("Implement remaining_steps()")


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    s1 = AgentSession(goal="Check DB", max_steps=3)
    s2 = AgentSession(goal="Check Auth")
    assert s1.remaining_steps() == 3

    r1 = ToolResult(tool_name="ping_db", ok=True, output="latency=12ms")
    s1.add_result(r1)
    assert s1.steps_used == 1
    assert s1.remaining_steps() == 2
    assert len(s1.results) == 1
    assert len(s2.results) == 0  # Ensures default_factory did NOT share lists!
    print("All Lesson 10 checks passed!")


if __name__ == "__main__":
    run_checks()
