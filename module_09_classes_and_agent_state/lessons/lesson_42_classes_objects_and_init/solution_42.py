# Lesson 42 Solution: Classes, Objects, __init__ & self


class StepBudget:
    """Tracks step budget consumption for one agent session."""

    default_limit = 5

    def __init__(self, owner, max_steps=None):
        self.owner = owner
        if max_steps is None:
            self.max_steps = StepBudget.default_limit
        else:
            self.max_steps = max_steps
        self.used = 0

    def remaining(self):
        """Return how many steps remain before hitting max_steps."""
        return self.max_steps - self.used

    def spend(self, amount=1):
        """Consume `amount` steps and return remaining steps.

        Raise ValueError if amount <= 0 or if spending would exceed max_steps.
        """
        if amount <= 0:
            raise ValueError("amount must be positive")
        if self.used + amount > self.max_steps:
            raise ValueError("step budget exceeded")
        self.used += amount
        return self.remaining()

    def status(self):
        """Return '<owner>: <used>/<max_steps> used (<remaining> left)'."""
        return f"{self.owner}: {self.used}/{self.max_steps} used ({self.remaining()} left)"


# ================= CHECKS =================
if __name__ == "__main__":
    print("=== Lesson 42 Solution Checks ===")

    b1 = StepBudget("alpha")
    b2 = StepBudget("beta", max_steps=3)
    assert StepBudget.default_limit == 5
    assert b1.max_steps == 5 and b2.max_steps == 3
    print("[PASS] Task 1: default_limit and __init__ configured correctly.")

    assert b2.remaining() == 3
    print("[PASS] Task 2: remaining() returns the correct step count.")

    left = b2.spend(2)
    assert left == 1 and b2.used == 2
    rejected_bad = False
    rejected_over = False
    try:
        b2.spend(0)
    except ValueError:
        rejected_bad = True
    try:
        b2.spend(2)
    except ValueError:
        rejected_over = True
    assert rejected_bad and rejected_over
    print("[PASS] Task 3: spend() tracks usage and guards boundaries.")

    b3 = StepBudget("ops-bot", max_steps=4)
    b3.spend(1)
    assert b3.status() == "ops-bot: 1/4 used (3 left)"
    print("[PASS] Task 4: status() matches expected format.")
