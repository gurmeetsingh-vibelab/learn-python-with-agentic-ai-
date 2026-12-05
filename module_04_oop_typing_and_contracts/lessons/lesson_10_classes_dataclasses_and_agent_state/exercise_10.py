"""Lesson 10 Exercise: Build Typed Dataclasses for Agent Results & Sessions.

WHAT YOU ARE BUILDING:
Two `@dataclass` models that form the state backbone of a tool-using AI agent:
1. `ToolResult`: a typed record storing `tool_name`, `ok`, and `output` for one tool call.
2. `AgentSession`: a session container tracking `goal`, `max_steps`, `steps_used`, and
   an isolated `results: list[ToolResult]` list, plus `add_result()` and `remaining_steps()`.

WHY IT MATTERS:
If two agent sessions accidentally share the same `results` list, or if `remaining_steps()`
can return negative numbers, multi-session agents corrupt each other's tool history.

HOW THE TESTS WORK:
`run_checks()` creates two separate `AgentSession` objects (`s1` and `s2`), adds a
`ToolResult` only to `s1`, and asserts that `s1.steps_used == 1`, `s1.remaining_steps() == 2`,
and `len(s2.results) == 0` (proving `field(default_factory=list)` isolated `s1` and `s2`).

HOW TO SOLVE:
1. Replace `pass` in `ToolResult` with the 3 required typed fields.
2. Replace `raise NotImplementedError(...)` inside `AgentSession.add_result` and
   `AgentSession.remaining_steps` with your implementation.
3. Run this file to verify:
       python module_04_oop_typing_and_contracts/lessons/lesson_10_classes_dataclasses_and_agent_state/exercise_10.py
"""

from dataclasses import dataclass, field


@dataclass
class ToolResult:
    """Represents the output of one tool execution.

    Required fields (in this exact order):
    - tool_name: str
    - ok: bool
    - output: str

    Worked Example:
    - `ToolResult(tool_name="ping_db", ok=True, output="latency=12ms")`
      creates an object where `r.tool_name == "ping_db"`, `r.ok is True`,
      and `r.output == "latency=12ms"`.

    Hint: Declare the 3 fields directly inside the class body as `name: type`
    annotations (no manual `__init__` needed because `@dataclass` generates it),
    then delete `pass`.
    """

    # TODO: Add the 3 typed fields above (remove `pass` once added)
    pass


@dataclass
class AgentSession:
    """Tracks one agent run's goal, step budget, and collected `ToolResult` items.

    Required fields:
    - goal: str
    - max_steps: int = 5
    - steps_used: int = 0
    - results: list[ToolResult] = field(default_factory=list)
    """

    goal: str
    max_steps: int = 5
    steps_used: int = 0
    # `field(default_factory=list)` calls `list()` per instance so `s1` and `s2` never share a list.
    results: list[ToolResult] = field(default_factory=list)

    def add_result(self, result: ToolResult) -> None:
        """Append `result` to `self.results` and increment `self.steps_used` by 1.

        Worked Example:
        - Starting with `s = AgentSession(goal="Check DB", max_steps=3)`
          (`steps_used == 0`, `results == []`),
          calling `s.add_result(ToolResult("ping_db", True, "ok"))`
          updates `s.steps_used` to `1` and `len(s.results)` to `1`.

        Hint: Use `self.results.append(result)` and `self.steps_used += 1`
        (don't forget `self.`, or Python will create a temporary local variable!).
        """
        # TODO: Implement add_result
        raise NotImplementedError("Implement add_result()")

    def remaining_steps(self) -> int:
        """Return remaining steps (`max(0, self.max_steps - self.steps_used)`).

        Worked Example:
        - With `max_steps=3` and `steps_used=1`, returns `2`.
        - If `steps_used` ever exceeded `max_steps` (e.g. `4 > 3`), `max(0, -1)`
          clamps the result cleanly to `0` instead of returning a negative count.
        """
        # TODO: Implement remaining_steps
        raise NotImplementedError("Implement remaining_steps()")


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    s1 = AgentSession(goal="Check DB", max_steps=3)
    s2 = AgentSession(goal="Check Auth")
    # Before any steps run, remaining_steps() equals max_steps (3)
    assert s1.remaining_steps() == 3

    r1 = ToolResult(tool_name="ping_db", ok=True, output="latency=12ms")
    s1.add_result(r1)
    # Adding 1 result must increment steps_used, shrink remaining_steps, and store r1
    assert s1.steps_used == 1
    assert s1.remaining_steps() == 2
    assert len(s1.results) == 1
    # Crucial check: `field(default_factory=list)` must keep s2's list empty & separate
    assert len(s2.results) == 0
    print("All Lesson 10 checks passed!")


if __name__ == "__main__":
    run_checks()
