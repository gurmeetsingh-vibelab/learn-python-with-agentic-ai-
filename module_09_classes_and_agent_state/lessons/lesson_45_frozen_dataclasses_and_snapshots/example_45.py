# Lesson 45: Frozen Dataclasses & Snapshots
# Build tamper-proof audit events and JSON-ready resumable state snapshots.

from dataclasses import FrozenInstanceError, asdict, dataclass, replace
import json


@dataclass(frozen=True)
class AuditEvent:
    step: int
    event_type: str
    detail: str
    ok: bool = True


@dataclass(frozen=True)
class StateSnapshot:
    session_id: str
    step: int
    status: str
    tokens_used: int = 0
    tags: tuple[str, ...] = ()
    events: tuple[AuditEvent, ...] = ()


def snapshot_from_dict(data):
    """Rebuild an immutable StateSnapshot from a parsed JSON dictionary."""
    events = tuple(
        AuditEvent(
            step=item["step"],
            event_type=item["event_type"],
            detail=item["detail"],
            ok=item["ok"],
        )
        for item in data["events"]
    )
    return StateSnapshot(
        session_id=data["session_id"],
        step=data["step"],
        status=data["status"],
        tokens_used=data["tokens_used"],
        tags=tuple(data["tags"]),
        events=events,
    )


def main():
    print("=== Lesson 45: Frozen Dataclasses & Snapshots ===")

    ev1 = AuditEvent(step=1, event_type="tool_call", detail="read_log(app.log)")
    ev2 = AuditEvent(step=2, event_type="finish", detail="summary delivered")

    # 1. Attempting to mutate a frozen dataclass raises FrozenInstanceError.
    try:
        ev1.detail = "tampered"
    except FrozenInstanceError as exc:
        print("Mutation blocked:", exc)

    # 2. Evolve state cleanly using dataclasses.replace().
    snap_v1 = StateSnapshot(
        session_id="sess-45",
        step=1,
        status="running",
        tokens_used=60,
        tags=("incident", "prod"),
        events=(ev1,),
    )
    snap_v2 = replace(
        snap_v1,
        step=2,
        status="completed",
        tokens_used=125,
        events=snap_v1.events + (ev2,),
    )

    print("snap_v1 unchanged step/status:", snap_v1.step, snap_v1.status)
    print("snap_v2 updated step/status:", snap_v2.step, snap_v2.status)

    # 3. Convert to a plain dict and serialize to JSON.
    payload_dict = asdict(snap_v2)
    payload_json = json.dumps(payload_dict, indent=2)
    print("JSON snapshot:")
    print(payload_json)

    # 4. Reload cleanly from JSON into a brand-new frozen snapshot.
    rebuilt = snapshot_from_dict(json.loads(payload_json))
    print("Round-trip equals original?:", rebuilt == snap_v2)


if __name__ == "__main__":
    main()
