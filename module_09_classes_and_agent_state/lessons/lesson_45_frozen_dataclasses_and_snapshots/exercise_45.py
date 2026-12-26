# Lesson 45 Exercise: Frozen Dataclasses & Snapshots
# Complete each # TODO section using frozen=True, replace(), asdict(), and json.
# Run this file until every check prints [PASS]!

from dataclasses import FrozenInstanceError, asdict, dataclass, replace
import json


# TODO (Task 1): Freeze both AuditRecord and RunCheckpoint with @dataclass(frozen=True)
@dataclass
class AuditRecord:
    seq: int
    action: str
    outcome: str
    ok: bool = True


@dataclass
class RunCheckpoint:
    run_id: str
    step: int
    status: str = "running"
    records: tuple[AuditRecord, ...] = ()


def advance_checkpoint(checkpoint, action, outcome, ok=True):
    """Return a NEW RunCheckpoint with step+1 and the new AuditRecord appended."""
    # TODO (Task 2): Create AuditRecord(seq=checkpoint.step + 1, ...) and use replace()
    return None


def checkpoint_to_json(checkpoint):
    """Serialize a RunCheckpoint to a JSON string using asdict() and json.dumps()."""
    # TODO (Task 3): Return json.dumps(asdict(checkpoint), indent=2)
    return ""


def checkpoint_from_json(raw_json):
    """Rebuild a RunCheckpoint from a JSON string produced by checkpoint_to_json()."""
    # TODO (Task 4): Parse raw_json with json.loads(), rebuild AuditRecord tuple,
    # and return RunCheckpoint(...)
    return None


# ================= CHECKS (do not edit below) =================
if __name__ == "__main__":
    print("=== Lesson 45 Exercise Checks ===")

    rec = AuditRecord(seq=1, action="lookup", outcome="found")
    frozen_ok = False
    try:
        rec.outcome = "changed"
    except FrozenInstanceError:
        frozen_ok = True
    if frozen_ok:
        print("[PASS] Task 1: AuditRecord is frozen and blocks mutation.")
    else:
        print("[TODO] Task 1: Add frozen=True to AuditRecord and RunCheckpoint.")

    cp0 = RunCheckpoint(run_id="run-9", step=0)
    cp1 = advance_checkpoint(cp0, "read_log", "3 errors found", ok=True)
    if cp1 is None:
        print("[TODO] Task 2: Implement advance_checkpoint() using replace().")
    elif (
        cp0.step == 0
        and len(cp0.records) == 0
        and cp1.step == 1
        and len(cp1.records) == 1
        and cp1.records[0].seq == 1
    ):
        print("[PASS] Task 2: advance_checkpoint() returns a new updated snapshot.")
    else:
        print("[FAIL] Task 2: advance_checkpoint() mutated input or built wrong record.")

    if cp1 is None:
        print("[TODO] Task 3: Complete Task 2 before testing checkpoint_to_json().")
    else:
        raw = checkpoint_to_json(cp1)
        if raw == "":
            print("[TODO] Task 3: Implement checkpoint_to_json().")
        elif '"run_id": "run-9"' in raw and '"action": "read_log"' in raw:
            print("[PASS] Task 3: checkpoint_to_json() emits valid JSON.")
        else:
            print("[FAIL] Task 3: Unexpected JSON output.")

        rebuilt = checkpoint_from_json(raw) if raw else None
        if rebuilt is None:
            print("[TODO] Task 4: Implement checkpoint_from_json().")
        elif rebuilt == cp1 and isinstance(rebuilt.records, tuple):
            print("[PASS] Task 4: checkpoint_from_json() restores an equal RunCheckpoint.")
        else:
            print("[FAIL] Task 4: Restored checkpoint did not match original.")
