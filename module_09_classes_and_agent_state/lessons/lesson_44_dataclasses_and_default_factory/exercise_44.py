# Lesson 44 Exercise: @dataclass & default_factory
# Complete each # TODO section using @dataclass and field(default_factory=...).
# Run this file until every check prints [PASS]!

from dataclasses import dataclass, field


# TODO (Task 1): Add @dataclass and declare required fields author: str, text: str,
# and optional field pinned: bool = False
@dataclass
class NoteItem:
    author: str = ""
    text: str = ""
    pinned: bool = False


# TODO (Task 2): Keep required fields BEFORE default fields:
#   name: str
#   argument: str
#   ok: bool = True
@dataclass
class ToolCall:
    name: str = ""
    argument: str = ""
    ok: bool = True


# TODO (Task 3): Update SessionNotebook so each instance gets its OWN fresh
# notes list, calls list, and tags dict using field(default_factory=...).
@dataclass
class SessionNotebook:
    session_id: str
    owner: str
    notes: list[NoteItem] = field(default_factory=list)
    calls: list[ToolCall] = field(default_factory=list)
    tags: dict[str, str] = field(default_factory=dict)

    def add_note(self, author, text, pinned=False):
        # TODO (Task 4): Append NoteItem(author=author, text=text, pinned=pinned) to self.notes
        pass


# ================= CHECKS (do not edit below) =================
if __name__ == "__main__":
    print("=== Lesson 44 Exercise Checks ===")

    try:
        NoteItem()
        note_requires_fields = False
    except TypeError:
        note_requires_fields = True

    n1 = NoteItem("agent", "restart safe", pinned=True)
    n2 = NoteItem("agent", "restart safe", pinned=True)
    if not note_requires_fields:
        print("[TODO] Task 1: Make author and text required fields (remove their '' defaults).")
    elif n1 == n2 and n1.pinned is True and "NoteItem(" in repr(n1):
        print("[PASS] Task 1: NoteItem dataclass has required fields, repr, and equality.")
    else:
        print("[FAIL] Task 1: Check NoteItem field definitions.")

    try:
        ToolCall()
        tool_requires_fields = False
    except TypeError:
        tool_requires_fields = True

    c1 = ToolCall("search_logs", "503")
    if not tool_requires_fields:
        print("[TODO] Task 2: Make name and argument required fields before ok: bool = True.")
    elif c1.name == "search_logs" and c1.argument == "503" and c1.ok is True:
        print("[PASS] Task 2: ToolCall defaults ok=True with required fields first.")
    else:
        print("[FAIL] Task 2: Check ToolCall field definitions.")

    nb_a = SessionNotebook("s1", "ops")
    nb_b = SessionNotebook("s2", "finops")
    nb_a.tags["tier"] = "gold"
    nb_a.calls.append(c1)
    if (
        nb_a.notes is not nb_b.notes
        and nb_a.calls is not nb_b.calls
        and nb_a.tags is not nb_b.tags
        and nb_b.tags == {}
    ):
        print("[PASS] Task 3: SessionNotebook uses independent default_factory containers.")
    else:
        print("[FAIL] Task 3: Mutable containers are shared between instances!")

    nb_a.add_note("ops", "confirmed outage", pinned=True)
    if len(nb_a.notes) == 0:
        print("[TODO] Task 4: Implement SessionNotebook.add_note().")
    elif nb_a.notes[0] == NoteItem("ops", "confirmed outage", True) and len(nb_b.notes) == 0:
        print("[PASS] Task 4: add_note() appends a NoteItem only to the target notebook.")
    else:
        print("[FAIL] Task 4: add_note() did not store the expected NoteItem.")
