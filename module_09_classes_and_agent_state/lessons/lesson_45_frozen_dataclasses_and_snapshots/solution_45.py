# Lesson 45 Solution: Frozen Dataclasses & Snapshots

from dataclasses import FrozenInstanceError, asdict, dataclass, replace
import json


@dataclass(frozen=True)
class AuditRecord:
    seq: int
    action: str
    outcome: str
    ok: bool = True


@dataclass(frozen=True)
class RunCheckpoint:
    run_id: str
    step: int
    status: str = "running"
    records: tuple[AuditRecord, ...] = ()


def advance_checkpoint(checkpoint, action, outcome, ok=True):
    """Return a NEW RunCheckpoint with step+1 and the new AuditRecord appended."""
    next_step = checkpoint.step + 1
    new_record = AuditRecord(seq=next_step, action=action, outcome=outcome, ok=ok)
    return replace(
        checkpoint,
        step=next_step,
        records=checkpoint.records + (new_record,),
    )


def checkpoint_to_json(checkpoint):
    """Serialize a RunCheckpoint to a JSON string using asdict() and json.dumps()."""
    return json.dumps(asdict(checkpoint), indent=2)


def checkpoint_from_json(raw_json):
    """Rebuild a RunCheckpoint from a JSON string produced by checkpoint_to_json()."""
    data = json.loads(raw_json)
    records = tuple(
        AuditRecord(
            seq=item["seq"],
            action=item["action"],
            outcome=item["outcome"],
            ok=item["ok"],
        )
        for item in data["records"]
    )
    return RunCheckpoint(
        run_id=data["run_id"],
        step=data["step"],
        status=data["status"],
        records=records,
    )


# ================= CHECKS =================
if __name__ == "__main__":
    print("=== Lesson 45 Solution Checks ===")

    rec = AuditRecord(seq=1, action="lookup", outcome="found")
    frozen_ok = False
    try:
        rec.outcome = "changed"
    except FrozenInstanceError:
        frozen_ok = True
    assert frozen_ok
    print("[PASS] Task 1: AuditRecord is frozen and blocks mutation.")

    cp0 = RunCheckpoint(run_id="run-9", step=0)
    cp1 = advance_checkpoint(cp0, "read_log", "3 errors found", ok=True)
    assert cp0.step == 0 and len(cp0.records) == 0
    assert cp1.step == 1 and cp1.records[0].seq == 1
    print("[PASS] Task 2: advance_checkpoint() returns a new updated snapshot.")

    raw = checkpoint_to_json(cp1)
    assert '"run_id": "run-9"' in raw and '"action": "read_log"' in raw
    print("[PASS] Task 3: checkpoint_to_json() emits valid JSON.")

    rebuilt = checkpoint_from_json(raw)
    assert rebuilt == cp1 and isinstance(rebuilt.records, tuple)
    print("[PASS] Task 4: checkpoint_from_json() restores an equal RunCheckpoint.")
