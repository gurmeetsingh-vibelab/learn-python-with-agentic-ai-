"""Lesson 10 Example: Classes & Dataclasses -> Explicit AgentState Models.

Run this file:
    python module_04_oop_typing_and_contracts/lessons/lesson_10_classes_dataclasses_and_agent_state/example_10.py
"""

from dataclasses import dataclass, field


# ------------------------------------------------------------------
# PART A: Simple Class vs. @dataclass Basics
# ------------------------------------------------------------------
class BankAccount:
    """Traditional Python class showing __init__, self, and a method."""

    def __init__(self, owner: str, balance: float = 0.0) -> None:
        self.owner = owner
        self.balance = balance

    def deposit(self, amount: float) -> None:
        self.balance += amount


@dataclass
class QuickNote:
    """@dataclass generates __init__ and __repr__ automatically."""

    title: str
    tags: list[str] = field(default_factory=list)


# ------------------------------------------------------------------
# PART B: Modeling Agent Messages & State with @dataclass
# ------------------------------------------------------------------
@dataclass
class Message:
    role: str
    content: str


@dataclass
class AgentState:
    goal: str
    max_steps: int = 4
    steps: int = 0
    finished: bool = False
    messages: list[Message] = field(default_factory=list)

    def add_message(self, role: str, content: str) -> None:
        self.messages.append(Message(role=role, content=content))

    def can_continue(self) -> bool:
        return not self.finished and self.steps < self.max_steps


def main() -> None:
    print("=== PART A: SIMPLE CLASS & DATACLASS BASICS ===")
    acct = BankAccount("Asha", 100.0)
    acct.deposit(50.0)
    note = QuickNote("Study OOP", tags=["python", "module04"])
    print(f"Account({acct.owner}) balance = ${acct.balance:.2f}")
    print("Dataclass auto-print:", note, "\n")

    print("=== PART B: AGENT STATE DATACLASS ===")
    state = AgentState(goal="Check checkout service health", max_steps=3)
    state.add_message("system", "You are an SRE Assistant.")
    state.add_message("user", state.goal)

    while state.can_continue():
        state.steps += 1
        state.add_message("tool", f"Step {state.steps}: checkout-api=200 OK")
        state.finished = True

    print(f"Finished={state.finished}, Steps={state.steps}/{state.max_steps}")
    for msg in state.messages:
        print(f"  [{msg.role}] {msg.content}")


if __name__ == "__main__":
    main()
