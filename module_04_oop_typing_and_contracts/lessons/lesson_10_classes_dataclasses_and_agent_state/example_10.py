"""Lesson 10 Example: Classes & Dataclasses -> Explicit AgentState Models.

WHAT WE ARE BUILDING:
1. Part A contrasts a traditional Python `class` (`BankAccount` with manual `__init__`,
   `self`, and `deposit()`) with a modern `@dataclass` (`QuickNote` using
   `field(default_factory=list)` so every instance gets its own independent list).
2. Part B models an AI agent's conversation (`Message`) and execution loop state
   (`AgentState`) with typed fields and state-transition methods (`add_message`, `can_continue`).

WHY IT MATTERS:
Storing agent state in untyped dictionaries (`state["msgs"][0]["txt"]`) causes silent
typo bugs and scattered loop guards. Typed `@dataclass` models keep data and safety
rules (`can_continue`) together in one verifiable source of truth.

HOW IT WORKS:
- `@dataclass` auto-generates `__init__`, `__repr__` (clean printing), and `__eq__`.
- `field(default_factory=list)` calls `list()` once per new instance instead of sharing
  one list across all objects.
- `AgentState.can_continue()` combines `not self.finished` and `self.steps < self.max_steps`
  into a single loop-guard method.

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
        # `__init__` runs automatically when `BankAccount(...)` is called.
        # `self` refers to the specific BankAccount instance being created;
        # assigning to `self.<name>` stores data on THIS instance, not on the class.
        # `balance: float = 0.0` provides a default if the caller omits `balance`.
        self.owner = owner
        self.balance = balance

    def deposit(self, amount: float) -> None:
        """Add `amount` to this account's balance (`-> None` means no return value)."""
        # `+=` adds `amount` onto `self.balance` and saves it back on this instance.
        self.balance += amount


@dataclass
class QuickNote:
    """`@dataclass` generates `__init__`, `__repr__`, and `__eq__` automatically."""

    title: str
    # Never write `tags: list[str] = []` — `default_factory=list` passes the `list`
    # function (no parentheses!) so Python calls `list()` fresh per new instance.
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
