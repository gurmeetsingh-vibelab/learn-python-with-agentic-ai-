# Lesson 43 Exercise: Encapsulation & Composition
# Complete each # TODO section using _private attributes, @property, and composition.
# Run this file until every check prints [PASS]!


class TokenMeter:
    """Encapsulated token budget meter with validated limit property."""

    def __init__(self, limit):
        self._limit = 0
        self._spent = 0
        # TODO (Task 1): Assign self.limit = limit so validation runs in __init__
        self._limit = limit

    @property
    def limit(self):
        return self._limit

    @limit.setter
    def limit(self, value):
        # TODO (Task 1): Reject bool, non-int, or value <= 0 with ValueError.
        # Also reject value < self._spent with ValueError.
        self._limit = value

    @property
    def spent(self):
        return self._spent

    @property
    def remaining(self):
        return self._limit - self._spent

    def charge(self, tokens):
        # TODO (Task 2): Reject bool, non-int, or tokens <= 0 with ValueError.
        # Raise RuntimeError if self._spent + tokens > self._limit.
        # Otherwise add tokens to self._spent.
        pass


class SafeNoteStore:
    """Encapsulated note list returning defensive copies."""

    def __init__(self):
        self._notes = []

    @property
    def notes(self):
        # TODO (Task 3): Return a shallow copy of self._notes so callers cannot mutate it
        return self._notes

    def add(self, text):
        clean = text.strip()
        if not clean:
            raise ValueError("note cannot be empty")
        self._notes.append(clean)


class MiniAgent:
    """Composed agent: HAS-A SafeNoteStore and TokenMeter."""

    def __init__(self, name, note_store, meter):
        self.name = name
        self.note_store = note_store
        self.meter = meter

    def record_thought(self, text, tokens):
        # TODO (Task 4): Charge self.meter first, then add text to self.note_store.
        # Return self.meter.remaining.
        return None


# ================= CHECKS (do not edit below) =================
if __name__ == "__main__":
    print("=== Lesson 43 Exercise Checks ===")

    bad_rejected = False
    try:
        TokenMeter(0)
    except ValueError:
        bad_rejected = True
    bool_rejected = False
    try:
        TokenMeter(True)
    except ValueError:
        bool_rejected = True
    if not bad_rejected or not bool_rejected:
        print("[TODO] Task 1: Validate limit setter (reject bool, non-int, <= 0, < spent).")
    else:
        print("[PASS] Task 1: TokenMeter.limit validates inputs properly.")

    m = TokenMeter(100)
    m.charge(40)
    if m.spent == 0:
        print("[TODO] Task 2: Implement TokenMeter.charge().")
    else:
        over_rejected = False
        try:
            m.charge(70)
        except RuntimeError:
            over_rejected = True
        if m.spent == 40 and m.remaining == 60 and over_rejected:
            print("[PASS] Task 2: TokenMeter.charge() tracks spend and blocks overrun.")
        else:
            print("[FAIL] Task 2: TokenMeter.charge() did not enforce token limit correctly.")

    store = SafeNoteStore()
    store.add("check logs")
    external = store.notes
    external.append("tamper")
    if len(store.notes) == 2:
        print("[TODO] Task 3: Return a copy from SafeNoteStore.notes property.")
    elif store.notes == ["check logs"]:
        print("[PASS] Task 3: SafeNoteStore.notes protects internal state.")
    else:
        print("[FAIL] Task 3: Unexpected SafeNoteStore.notes contents.")

    agent = MiniAgent("helper", SafeNoteStore(), TokenMeter(50))
    left = agent.record_thought("inspect api", 20)
    if left is None:
        print("[TODO] Task 4: Implement MiniAgent.record_thought().")
    elif left == 30 and agent.note_store.notes == ["inspect api"]:
        print("[PASS] Task 4: MiniAgent coordinates composed components cleanly.")
    else:
        print("[FAIL] Task 4: MiniAgent.record_thought() returned unexpected state.")
