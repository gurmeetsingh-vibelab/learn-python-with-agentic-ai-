# Lesson 42 Exercise: Classes, Objects, __init__ & self
# Complete each # TODO section using Python classes and methods.
# Run this file until every check prints [PASS]!


class StepBudget:
    """Tracks step budget consumption for one agent session."""

    # TODO (Task 1): Add class attribute default_limit = 5
    default_limit = None

    def __init__(self, owner, max_steps=None):
        # TODO (Task 1): Save self.owner, self.max_steps (use StepBudget.default_limit if None),
        # and initialize self.used = 0
        self.owner = owner
        self.max_steps = max_steps
        self.used = 0

    def remaining(self):
        """Return how many steps remain before hitting max_steps."""
        # TODO (Task 2): Return self.max_steps - self.used
        return None

    def spend(self, amount=1):
        """Consume `amount` steps and return remaining steps.

        Raise ValueError if amount <= 0 or if spending would exceed max_steps.
        """
        # TODO (Task 3): Validate amount and remaining capacity, increment self.used,
        # and return self.remaining()
        return None

    def status(self):
        """Return '<owner>: <used>/<max_steps> used (<remaining> left)'."""
        # TODO (Task 4): Return the formatted status string
        return ""


# ================= CHECKS (do not edit below) =================
if __name__ == "__main__":
    print("=== Lesson 42 Exercise Checks ===")

    if StepBudget.default_limit is None:
        print("[TODO] Task 1: Set class attribute default_limit = 5 and handle max_steps=None.")
    else:
        b1 = StepBudget("alpha")
        b2 = StepBudget("beta", max_steps=3)
        if (
            StepBudget.default_limit == 5
            and b1.owner == "alpha"
            and b1.max_steps == 5
            and b1.used == 0
            and b2.max_steps == 3
        ):
            print("[PASS] Task 1: default_limit and __init__ configured correctly.")
        else:
            print("[FAIL] Task 1: Check default_limit and __init__ attribute assignments.")

    if StepBudget.default_limit is None:
        print("[TODO] Task 2: Complete Task 1 before testing remaining().")
    else:
        b = StepBudget("alpha", max_steps=4)
        rem = b.remaining()
        if rem is None:
            print("[TODO] Task 2: Implement remaining().")
        elif rem == 4:
            print("[PASS] Task 2: remaining() returns the correct step count.")
        else:
            print(f"[FAIL] Task 2: Expected 4 remaining, got {rem!r}.")

    if StepBudget.default_limit is None:
        print("[TODO] Task 3: Complete Task 1 before testing spend().")
    else:
        b = StepBudget("worker", max_steps=3)
        left = b.spend(2)
        if left is None:
            print("[TODO] Task 3: Implement spend().")
        else:
            rejected_bad = False
            rejected_over = False
            try:
                b.spend(0)
            except ValueError:
                rejected_bad = True
            try:
                b.spend(2)
            except ValueError:
                rejected_over = True
            if left == 1 and b.used == 2 and rejected_bad and rejected_over:
                print("[PASS] Task 3: spend() tracks usage and guards boundaries.")
            else:
                print("[FAIL] Task 3: spend() did not update usage or raise ValueError properly.")

    if StepBudget.default_limit is None:
        print("[TODO] Task 4: Complete Task 1 before testing status().")
    else:
        b = StepBudget("ops-bot", max_steps=4)
        b.spend(1)
        msg = b.status()
        if msg == "":
            print("[TODO] Task 4: Implement status().")
        elif msg == "ops-bot: 1/4 used (3 left)":
            print("[PASS] Task 4: status() matches expected format.")
        else:
            print(f"[FAIL] Task 4: Got {msg!r}, expected 'ops-bot: 1/4 used (3 left)'.")
