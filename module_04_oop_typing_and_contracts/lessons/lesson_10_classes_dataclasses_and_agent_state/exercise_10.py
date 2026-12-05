"""Lesson 10 Exercise: Build Typed Dataclasses for Agent Results & Sessions.

THE BIG PICTURE:
This exercise is Step 1 of 3 toward the Typed Agent SDK in
`project_typed_agent_sdk`. Here you build `ToolResult` and `AgentSession`—the
typed `@dataclass` state models that track every tool call and step budget.

THE PROBLEM WE ARE SOLVING:
If two agent sessions accidentally share the same `results` list, or if
`remaining_steps()` returns negative numbers after hitting `max_steps`,
multi-session agents corrupt each other's tool history and budgets.

HOW THE TESTS WORK:
`run_checks()` creates two separate `AgentSession` objects (`s1` and `s2`), adds
a `ToolResult` only to `s1`, and verifies `s1.steps_used == 1`,
`s1.remaining_steps() == 2`, and `len(s2.results) == 0` (list isolation).

HOW TO SOLVE:
1. Replace `pass` in `ToolResult` with the 3 required typed fields.
2. Replace `raise NotImplementedError(...)` inside `AgentSession.add_result` and
   `AgentSession.remaining_steps` with your implementation.
3. Run this file to verify:
       python module_04_oop_typing_and_contracts/lessons/lesson_10_classes_dataclasses_and_agent_state/exercise_10.py
"""

from dataclasses import dataclass, field
import sys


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


def _check(label: str, condition: bool) -> None:
    """Print a friendly [PASS]/[FAIL] line and raise AssertionError on failure."""
    status = "[PASS]" if condition else "[FAIL]"
    print(f"{status} {label}")
    if not condition:
        raise AssertionError(label)


def run_checks() -> None:
    """Self-test checks: verify ToolResult and AgentSession behavior."""
    try:
        s1 = AgentSession(goal="Check DB", max_steps=3)
        s2 = AgentSession(goal="Check Auth")
        _check("initial remaining_steps() == 3", s1.remaining_steps() == 3)

        r1 = ToolResult(tool_name="ping_db", ok=True, output="latency=12ms")
        s1.add_result(r1)
        _check("add_result increments steps_used to 1", s1.steps_used == 1)
        _check("remaining_steps() shrinks to 2", s1.remaining_steps() == 2)
        _check("s1.results stores 1 ToolResult", len(s1.results) == 1)
        _check("s2.results stays isolated and empty", len(s2.results) == 0)
    except NotImplementedError as err:
        print(f"[TODO] {err} — complete the TODO sections above and re-run.")
        sys.exit(1)
    except TypeError as err:
        print(f"[TODO] Complete ToolResult fields first ({err}).")
        sys.exit(1)
    print("All Lesson 10 checks passed!\n")


def live_scenario_demo() -> None:
    """Run a short live SDK session demo using the learner's dataclasses."""
    print("=== LIVE SCENARIO DEMO ===")
    session = AgentSession(goal="Verify checkout service health", max_steps=3)
    session.add_result(ToolResult(tool_name="ping_db", ok=True, output="latency=12ms"))
    session.add_result(ToolResult(tool_name="check_api", ok=True, output="status=200"))
    print(f"Goal: {session.goal}")
    print(f"Steps used: {session.steps_used}, Remaining: {session.remaining_steps()}")
    for res in session.results:
        print(f"  - {res.tool_name}: ok={res.ok}, output={res.output}")


def interactive_playground() -> None:
    """Interactive playground to log ToolResult items into an AgentSession."""
    print("\n--- Interactive Playground (Lesson 10) ---")
    print("Log tool results into an AgentSession (Enter=default, q=quit).")
    session = AgentSession(goal="Interactive Triage", max_steps=3)
    while session.remaining_steps() > 0:
        try:
            tool = input("Tool name [ping_db]: ").strip()
            if tool.lower() == "q":
                break
            tool = tool or "ping_db"
            output = input("Tool output [200 OK]: ").strip()
            if output.lower() == "q":
                break
            output = output or "200 OK"
        except (EOFError, KeyboardInterrupt):
            print()
            break
        session.add_result(ToolResult(tool_name=tool, ok=True, output=output))
        print(f"  Logged! steps_used={session.steps_used}, remaining={session.remaining_steps()}")


if __name__ == "__main__":
    run_checks()
    live_scenario_demo()
    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_playground()
