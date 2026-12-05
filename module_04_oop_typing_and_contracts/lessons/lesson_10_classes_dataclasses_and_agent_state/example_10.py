"""Lesson 10 Example: Classes & Dataclasses -> Explicit AgentState Models.

THE BIG PICTURE:
This lesson is Step 1 of 3 toward building the Typed Agent SDK in
`project_typed_agent_sdk`. In Step 1, you replace fragile untyped dicts with
explicit `@dataclass` domain models (`Message`, `ToolConfig`, `AgentState`).
Step 2 (Lesson 11) adds swappable `Protocol` providers, and Step 3 (Lesson 12)
adds runtime JSON schema validation.

THE PROBLEM WE ARE SOLVING:
Storing agent state in untyped dictionaries (`state["msgs"][0]["txt"]`) causes
silent typo bugs, scattered loop guards, and shared-list mutations across runs.
Typed `@dataclass` models with `field(default_factory=list)` keep each agent's
data, defaults, and safety rules (`can_continue`) in one verifiable place.

Run this file:
    python module_04_oop_typing_and_contracts/lessons/lesson_10_classes_dataclasses_and_agent_state/example_10.py
"""

from dataclasses import dataclass, field
import sys


# ------------------------------------------------------------------
# PART A: Traditional `class` vs. `@dataclass` in the Agent SDK Domain
# ------------------------------------------------------------------
class StepBudget:
    """Traditional Python class showing `__init__`, `self`, and a method."""

    def __init__(self, agent_name: str, max_steps: int = 3) -> None:
        # `__init__` runs automatically when `StepBudget(...)` is called.
        # `self` refers to THIS specific instance; `self.<attr>` stores per-object state.
        # `max_steps: int = 3` supplies a default when the caller omits it.
        self.agent_name = agent_name
        self.max_steps = max_steps
        self.used = 0

    def consume_step(self) -> bool:
        """Consume one step if budget remains; return True if allowed."""
        if self.used >= self.max_steps:
            return False
        # `+= 1` increments `self.used` in place on this instance only.
        self.used += 1
        return True


@dataclass
class ToolConfig:
    """`@dataclass` auto-generates `__init__`, `__repr__`, and `__eq__`."""

    name: str
    # Never write `required_args: list[str] = []` — `default_factory=list` passes
    # the `list` constructor (no `()`) so every instance gets its own fresh list.
    required_args: list[str] = field(default_factory=list)


# ------------------------------------------------------------------
# PART B: Modeling Agent Messages & State with `@dataclass`
# ------------------------------------------------------------------
@dataclass
class Message:
    """One conversation turn inside an agent's message history."""

    role: str
    content: str


@dataclass
class AgentState:
    """Typed state container tracking an agent's goal, step budget, and messages."""

    # Required fields without defaults (`goal`) must come BEFORE fields with defaults.
    goal: str
    max_steps: int = 4
    steps: int = 0
    finished: bool = False
    messages: list[Message] = field(default_factory=list)

    def add_message(self, role: str, content: str) -> None:
        """Append a typed `Message` object to `self.messages`."""
        self.messages.append(Message(role=role, content=content))

    def can_continue(self) -> bool:
        """Return True only while unfinished AND still under the step limit."""
        return not self.finished and self.steps < self.max_steps


def run_agent_demo(goal: str, max_steps: int) -> AgentState:
    """Create an `AgentState` and step through a simulated tool-check loop."""
    state = AgentState(goal=goal, max_steps=max_steps)
    state.add_message("system", "You are an SRE Assistant.")
    state.add_message("user", state.goal)

    # Loop stops automatically if `finished` becomes True OR `steps == max_steps`.
    while state.can_continue():
        state.steps += 1
        state.add_message("tool", f"Step {state.steps}: service_check=200 OK")
        if state.steps >= 1:
            state.finished = True
    return state


def interactive_sandbox() -> None:
    """Let the learner test custom goals and step budgets interactively."""
    print("\n--- Interactive Sandbox (Lesson 10) ---")
    print("Test AgentState with your own goal & step budget (Enter=default, q=quit).")
    while True:
        try:
            raw_goal = input("Goal [Check checkout health]: ").strip()
            if raw_goal.lower() == "q":
                break
            goal = raw_goal or "Check checkout health"

            raw_steps = input("Max steps [3]: ").strip()
            if raw_steps.lower() == "q":
                break
            max_steps = int(raw_steps) if raw_steps else 3
        except ValueError:
            print("  Please enter a whole number for max steps (e.g. 3).")
            continue
        except (EOFError, KeyboardInterrupt):
            print()
            break

        state = run_agent_demo(goal=goal, max_steps=max_steps)
        print(
            f"  Result -> finished={state.finished}, "
            f"steps={state.steps}/{state.max_steps}, "
            f"can_continue={state.can_continue()}"
        )
        for msg in state.messages:
            print(f"    [{msg.role}] {msg.content}")


def main() -> None:
    print("=== PART A: CLASS vs. DATACLASS IN THE AGENT SDK ===")
    budget = StepBudget("triage-agent", max_steps=2)
    print(f"Step 1 allowed? {budget.consume_step()} (used={budget.used}/{budget.max_steps})")
    tool_a = ToolConfig("check_service", required_args=["service"])
    tool_b = ToolConfig("list_alerts")
    # `@dataclass` generated `__repr__`, and `tool_b.required_args` is an independent `[]`.
    print("Dataclass auto-print:", tool_a)
    print("Isolated default list:", tool_b, "\n")

    print("=== PART B: AGENT STATE DATACLASS ===")
    state = run_agent_demo(goal="Check checkout service health", max_steps=3)
    print(f"Finished={state.finished}, Steps={state.steps}/{state.max_steps}")
    for msg in state.messages:
        print(f"  [{msg.role}] {msg.content}")

    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_sandbox()


if __name__ == "__main__":
    main()
