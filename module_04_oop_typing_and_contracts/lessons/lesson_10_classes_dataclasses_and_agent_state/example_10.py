"""Lesson 10 Example: Classes & Dataclasses -> Explicit AgentState Models.

What this script demonstrates:
- Part A: Defining a traditional class (`BankAccount`) with `__init__`, `self`, and
          instance methods, alongside a `@dataclass` (`QuickNote`) using
          `field(default_factory=list)` so each instance gets its own list.
- Part B: Modeling conversation turns (`Message`) and agent execution state
          (`AgentState`) with typed fields and state-transition methods.

Run this file:
    python module_04_oop_typing_and_contracts/lessons/lesson_10_classes_dataclasses_and_agent_state/example_10.py
"""

from dataclasses import dataclass, field


# ------------------------------------------------------------------
# PART A: Simple Class vs. @dataclass Basics
# ------------------------------------------------------------------
class BankAccount:
    """Traditional Python class showing `__init__`, `self`, and a method."""

    def __init__(self, owner: str, balance: float = 0.0) -> None:
        # `self` refers to the specific BankAccount instance being created.
        # Assigning to `self.<name>` stores data on THIS instance, not on the class.
        self.owner = owner
        self.balance = balance

    def deposit(self, amount: float) -> None:
        """Add `amount` to this account's balance (`-> None` means no return value)."""
        self.balance += amount


@dataclass
class QuickNote:
    """`@dataclass` generates `__init__`, `__repr__`, and `__eq__` automatically."""

    title: str
    # Never write `tags: list[str] = []` — `default_factory=list` calls `list()`
    # once per new instance so two QuickNote objects never share the same list.
    tags: list[str] = field(default_factory=list)


# ------------------------------------------------------------------
# PART B: Modeling Agent Messages & State with @dataclass
# ------------------------------------------------------------------
@dataclass
class Message:
    """One conversation turn inside an agent's message history."""

    role: str
    content: str


@dataclass
class AgentState:
    """Typed state container tracking an agent's goal, step budget, and messages."""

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


def main() -> None:
    print("=== PART A: SIMPLE CLASS & DATACLASS BASICS ===")
    acct = BankAccount("Asha", 100.0)
    acct.deposit(50.0)  # Python passes `acct` automatically as `self`
    note = QuickNote("Study OOP", tags=["python", "module04"])
    # `:.2f` formats the float with exactly 2 decimal places (e.g., 150.00)
    print(f"Account({acct.owner}) balance = ${acct.balance:.2f}")
    # `@dataclass` generated `__repr__`, so `print(note)` prints cleanly
    print("Dataclass auto-print:", note, "\n")

    print("=== PART B: AGENT STATE DATACLASS ===")
    state = AgentState(goal="Check checkout service health", max_steps=3)
    state.add_message("system", "You are an SRE Assistant.")
    state.add_message("user", state.goal)

    # Loop terminates automatically if either `finished` becomes True or `steps == max_steps`
    while state.can_continue():
        state.steps += 1
        state.add_message("tool", f"Step {state.steps}: checkout-api=200 OK")
        state.finished = True

    print(f"Finished={state.finished}, Steps={state.steps}/{state.max_steps}")
    for msg in state.messages:
        print(f"  [{msg.role}] {msg.content}")


if __name__ == "__main__":
    main()
