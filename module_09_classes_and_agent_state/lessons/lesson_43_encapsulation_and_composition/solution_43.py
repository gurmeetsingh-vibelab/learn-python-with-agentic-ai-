# Lesson 43 Solution: Encapsulation & Composition


class TokenMeter:
    """Encapsulated token budget meter with validated limit property."""

    def __init__(self, limit):
        self._limit = 0
        self._spent = 0
        self.limit = limit

    @property
    def limit(self):
        return self._limit

    @limit.setter
    def limit(self, value):
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError("limit must be a positive int")
        if value < self._spent:
            raise ValueError("limit cannot be less than spent tokens")
        self._limit = value

    @property
    def spent(self):
        return self._spent

    @property
    def remaining(self):
        return self._limit - self._spent

    def charge(self, tokens):
        if isinstance(tokens, bool) or not isinstance(tokens, int) or tokens <= 0:
            raise ValueError("tokens must be a positive int")
        if self._spent + tokens > self._limit:
            raise RuntimeError("token limit exceeded")
        self._spent += tokens


class SafeNoteStore:
    """Encapsulated note list returning defensive copies."""

    def __init__(self):
        self._notes = []

    @property
    def notes(self):
        return list(self._notes)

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
        self.meter.charge(tokens)
        self.note_store.add(text)
        return self.meter.remaining


# ================= CHECKS =================
if __name__ == "__main__":
    print("=== Lesson 43 Solution Checks ===")

    for bad in (0, -5, True, "10"):
        try:
            TokenMeter(bad)
            raise AssertionError(f"Should have rejected {bad!r}")
        except ValueError:
            pass
    print("[PASS] Task 1: TokenMeter.limit validates inputs properly.")

    m = TokenMeter(100)
    m.charge(40)
    try:
        m.charge(70)
        raise AssertionError("Should have raised RuntimeError")
    except RuntimeError:
        pass
    assert m.spent == 40 and m.remaining == 60
    print("[PASS] Task 2: TokenMeter.charge() tracks spend and blocks overrun.")

    store = SafeNoteStore()
    store.add("check logs")
    external = store.notes
    external.append("tamper")
    assert store.notes == ["check logs"]
    print("[PASS] Task 3: SafeNoteStore.notes protects internal state.")

    agent = MiniAgent("helper", SafeNoteStore(), TokenMeter(50))
    left = agent.record_thought("inspect api", 20)
    assert left == 30 and agent.note_store.notes == ["inspect api"]
    print("[PASS] Task 4: MiniAgent coordinates composed components cleanly.")
