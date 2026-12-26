"""Lesson 35 Example: Reading, Writing, CSV & Append-Only JSONL Audit Logs."""

import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory


def append_audit_event(audit_path, event):
    """Append one JSON record as a single line to a .jsonl audit log."""
    with open(audit_path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(event) + "\n")


def load_audit_events(audit_path):
    """Read every JSON line from an audit log back into a list of dicts."""
    events = []
    with open(audit_path, "r", encoding="utf-8") as handle:
        for line in handle:
            cleaned = line.strip()
            if cleaned:
                events.append(json.loads(cleaned))
    return events


def main():
    print("=== Lesson 35: Files, CSV & JSONL Audit Logs ===")

    with TemporaryDirectory() as tmp_name:
        ws = Path(tmp_name)

        # 1. Write and read a plain-text log file
        log_file = ws / "app.log"
        log_text = (
            "INFO service started\n"
            "WARN retry queue depth=3\n"
            "ERROR 503 checkout timeout\n"
        )
        log_file.write_text(log_text, encoding="utf-8")

        lines = log_file.read_text(encoding="utf-8").splitlines()
        errors = [line for line in lines if "ERROR" in line]
        print(f"Total log lines: {len(lines)} | Error lines: {len(errors)}")
        print(f"First error    : {errors[0]}")

        # 2. Write and read CSV rows as dicts with csv.DictReader
        csv_file = ws / "services.csv"
        csv_content = (
            "service,owner,tier\n"
            "checkout,payments-team,critical\n"
            "search,discovery-team,standard\n"
        )
        with open(csv_file, "w", encoding="utf-8") as handle:
            handle.write(csv_content)

        print("\nRunbook catalog (csv.DictReader):")
        with open(csv_file, "r", encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                print(f"  - {row['service']} ({row['tier']}) -> {row['owner']}")

        # 3. Append-only JSONL audit trail
        audit_file = ws / "audit.jsonl"
        append_audit_event(audit_file, {"step": 1, "tool": "read_log", "status": "ok"})
        append_audit_event(audit_file, {"step": 2, "tool": "lookup_csv", "status": "ok"})
        append_audit_event(audit_file, {"step": 3, "tool": "summarize", "status": "done"})

        records = load_audit_events(audit_file)
        print(f"\nAudit trail ({len(records)} records in {audit_file.name}):")
        for record in records:
            print(f"  Step {record['step']}: {record['tool']} -> {record['status']}")


if __name__ == "__main__":
    main()
