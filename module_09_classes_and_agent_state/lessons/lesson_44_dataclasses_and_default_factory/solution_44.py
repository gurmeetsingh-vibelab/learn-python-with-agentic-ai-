# Lesson 44 Solution: @dataclass & default_factory

from dataclasses import dataclass, field


@dataclass
class NoteItem:
    author: str
    text: str
    pinned: bool = False


@dataclass
class ToolCall:
    name: str
    argument: str
    ok: bool = True


@dataclass
class SessionNotebook:
    session_id: str
    owner: str
    notes: list[NoteItem] = field(default_factory=list)
    calls: list[ToolCall] = field(default_factory=list)
    tags: dict[str, str] = field(default_factory=dict)

    def add_note(self, author, text, pinned=False):
        self.notes.append(NoteItem(author=author, text=text, pinned=pinned))


# ================= CHECKS =================
if __name__ == "__main__":
    print("=== Lesson 44 Solution Checks ===")

    n1 = NoteItem("agent", "restart safe", pinned=True)
    n2 = NoteItem("agent", "restart safe", pinned=True)
    assert n1 == n2 and n1.pinned is True and "NoteItem(" in repr(n1)
    print("[PASS] Task 1: NoteItem dataclass supports repr and value equality.")

    c1 = ToolCall("search_logs", "503")
    assert c1.name == "search_logs" and c1.argument == "503" and c1.ok is True
    print("[PASS] Task 2: ToolCall defaults ok=True with required fields first.")

    nb_a = SessionNotebook("s1", "ops")
    nb_b = SessionNotebook("s2", "finops")
    nb_a.tags["tier"] = "gold"
    nb_a.calls.append(c1)
    assert nb_a.notes is not nb_b.notes and nb_b.tags == {}
    print("[PASS] Task 3: SessionNotebook uses independent default_factory containers.")

    nb_a.add_note("ops", "confirmed outage", pinned=True)
    assert nb_a.notes[0] == NoteItem("ops", "confirmed outage", True)
    assert len(nb_b.notes) == 0
    print("[PASS] Task 4: add_note() appends a NoteItem only to the target notebook.")
