"""Lesson 35 Solution: Reading, Writing Files & Append-Only JSONL."""

import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory


def run_solution():
    with TemporaryDirectory() as tmp_name:
        ws = Path(tmp_name)

        # Task 1: Write and count lines in a UTF-8 log file
        log_path = ws / "server.log"
        log_path.write_text("INFO boot\nERROR 503 db\nERROR 502 api\n", encoding="utf-8")
        lines = log_path.read_text(encoding="utf-8").splitlines()
        error_lines = [line for line in lines if "ERROR" in line]

        # Task 2: Parse a CSV table with csv.DictReader
        csv_path = ws / "owners.csv"
        csv_path.write_text("service,owner\ndb,infra\napi,platform\n", encoding="utf-8")
        owners = {}
        with open(csv_path, "r", encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                owners[row["service"]] = row["owner"]

        # Task 3: Append 2 events to an append-only .jsonl file
        audit_path = ws / "audit.jsonl"
        events_to_write = [
            {"step": 1, "action": "scan"},
            {"step": 2, "action": "report"},
        ]
        for event in events_to_write:
            with open(audit_path, "a", encoding="utf-8") as handle:
                handle.write(json.dumps(event) + "\n")

        # Task 4: Read the .jsonl file back into a list of dicts
        loaded_events = []
        with open(audit_path, "r", encoding="utf-8") as handle:
            for line in handle:
                cleaned = line.strip()
                if cleaned:
                    loaded_events.append(json.loads(cleaned))

        # ================= CHECKS =================
        print("=== Lesson 35 Solution Checks ===")

        if error_lines == ["ERROR 503 db", "ERROR 502 api"]:
            print("[PASS] Task 1: Wrote UTF-8 log and filtered 2 ERROR lines.")
        else:
            print(f"[FAIL] Task 1: Unexpected error_lines={error_lines!r}.")

        if owners == {"db": "infra", "api": "platform"}:
            print("[PASS] Task 2: Parsed CSV into service->owner dictionary.")
        else:
            print(f"[FAIL] Task 2: Unexpected owners={owners!r}.")

        raw_lines = audit_path.read_text(encoding="utf-8").splitlines()
        if len(raw_lines) == 2:
            print("[PASS] Task 3: audit.jsonl contains 2 appended JSON lines.")
        else:
            print(f"[FAIL] Task 3: Expected 2 lines in audit.jsonl, got {len(raw_lines)}.")

        if loaded_events == events_to_write:
            print("[PASS] Task 4: Loaded exact event dicts back from JSONL.")
        else:
            print(f"[FAIL] Task 4: Unexpected loaded_events={loaded_events!r}.")


if __name__ == "__main__":
    run_solution()
