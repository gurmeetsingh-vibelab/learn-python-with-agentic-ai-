"""Lesson 35 Exercise: Reading, Writing Files & Append-Only JSONL.

Complete each # TODO section using TemporaryDirectory(), open(), csv.DictReader,
and json.dumps() / json.loads().
Run this file until every check at the bottom prints [PASS]!
"""

import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory


def run_exercise():
    with TemporaryDirectory() as tmp_name:
        ws = Path(tmp_name)

        # --- Task 1: Write and count lines in a UTF-8 log file ---
        # TODO: Write three lines to `log_path`:
        #   "INFO boot\nERROR 503 db\nERROR 502 api\n"
        # Read it back with .read_text(encoding="utf-8").splitlines()
        # and store all lines containing "ERROR" in `error_lines`.
        log_path = ws / "server.log"
        error_lines = []

        # --- Task 2: Parse a CSV table with csv.DictReader ---
        csv_path = ws / "owners.csv"
        csv_path.write_text("service,owner\ndb,infra\napi,platform\n", encoding="utf-8")
        # TODO: Open csv_path with mode "r", encoding="utf-8", newline=""
        # Build a dict `owners` mapping row["service"] -> row["owner"]
        owners = {}

        # --- Task 3: Append 2 events to an append-only .jsonl file ---
        audit_path = ws / "audit.jsonl"
        events_to_write = [
            {"step": 1, "action": "scan"},
            {"step": 2, "action": "report"},
        ]
        # TODO: Use `with open(audit_path, "a", encoding="utf-8") as f:`
        #       to write each event as json.dumps(event) + "\n"

        # --- Task 4: Read the .jsonl file back into a list of dicts ---
        # TODO: Read each non-empty line from audit_path using json.loads()
        #       and store the dicts in `loaded_events`.
        loaded_events = []

        # ================= CHECKS (do not edit below) =================
        print("=== Lesson 35 Exercise Checks ===")

        if not log_path.exists() and error_lines == []:
            print("[TODO] Task 1: Write server.log and collect ERROR lines.")
        elif error_lines == ["ERROR 503 db", "ERROR 502 api"]:
            print("[PASS] Task 1: Wrote UTF-8 log and filtered 2 ERROR lines.")
        else:
            print(f"[FAIL] Task 1: Unexpected error_lines={error_lines!r}.")

        if owners == {}:
            print("[TODO] Task 2: Parse owners.csv with csv.DictReader.")
        elif owners == {"db": "infra", "api": "platform"}:
            print("[PASS] Task 2: Parsed CSV into service->owner dictionary.")
        else:
            print(f"[FAIL] Task 2: Unexpected owners={owners!r}.")

        if not audit_path.exists():
            print("[TODO] Task 3: Append events to audit.jsonl in mode 'a'.")
        else:
            raw_lines = audit_path.read_text(encoding="utf-8").splitlines()
            if len(raw_lines) == 2:
                print("[PASS] Task 3: audit.jsonl contains 2 appended JSON lines.")
            else:
                print(f"[FAIL] Task 3: Expected 2 lines in audit.jsonl, got {len(raw_lines)}.")

        if loaded_events == []:
            print("[TODO] Task 4: Load JSON lines from audit.jsonl into loaded_events.")
        elif loaded_events == events_to_write:
            print("[PASS] Task 4: Loaded exact event dicts back from JSONL.")
        else:
            print(f"[FAIL] Task 4: Unexpected loaded_events={loaded_events!r}.")


if __name__ == "__main__":
    run_exercise()
