"""Lesson 34 Exercise: pathlib.Path & Directories.

Complete each # TODO section using pathlib.Path and TemporaryDirectory().
No files will be left behind in the repository!
Run this file until every check at the bottom prints [PASS]!
"""

from pathlib import Path
from tempfile import TemporaryDirectory


def run_exercise():
    with TemporaryDirectory() as tmp_name:
        root = Path(tmp_name)

        # --- Task 1: Build nested directories with / and .mkdir() ---
        # TODO: Create `logs_dir = root / "agent_ws" / "logs"`
        #       and create it on disk with parents=True, exist_ok=True
        logs_dir = root
        # (replace above and add .mkdir call)

        # --- Task 2: Create two .log files and one .txt note ---
        # TODO: Inside logs_dir, create:
        #   - "billing.log" with text "200 ok"
        #   - "gateway.log" with text "503 timeout"
        #   - "readme.txt"  with text "ignore me"
        sample_file = logs_dir / "missing.log"

        # --- Task 3: Extract Path metadata ---
        # TODO: Using `sample_file` (set it to logs_dir / "gateway.log"):
        #   - file_stem   -> "gateway"
        #   - file_suffix -> ".log"
        #   - parent_name -> "logs"
        file_stem = ""
        file_suffix = ""
        parent_name = ""

        # --- Task 4: Find only .log files with .glob() ---
        # TODO: Collect sorted filenames (strings) of all "*.log" files in logs_dir
        found_log_names = []

        # ================= CHECKS (do not edit below) =================
        print("=== Lesson 34 Exercise Checks ===")

        if logs_dir == root:
            print("[TODO] Task 1: Build logs_dir = root / 'agent_ws' / 'logs' and call .mkdir().")
        elif logs_dir.exists() and logs_dir.is_dir() and logs_dir.name == "logs":
            print("[PASS] Task 1: Nested logs_dir created safely.")
        else:
            print(f"[FAIL] Task 1: logs_dir={logs_dir} does not exist as 'logs' directory.")

        expected_files = ["billing.log", "gateway.log", "readme.txt"]
        existing = [name for name in expected_files if (logs_dir / name).is_file()]
        if len(existing) == 0:
            print("[TODO] Task 2: Create billing.log, gateway.log, and readme.txt inside logs_dir.")
        elif existing == expected_files:
            print("[PASS] Task 2: All three workspace files created.")
        else:
            print(f"[FAIL] Task 2: Expected {expected_files}, found {existing}.")

        if file_stem == "" and file_suffix == "" and parent_name == "":
            print("[TODO] Task 3: Extract file_stem, file_suffix, and parent_name from sample_file.")
        elif file_stem == "gateway" and file_suffix == ".log" and parent_name == "logs":
            print("[PASS] Task 3: Path metadata (.stem, .suffix, .parent.name) extracted correctly.")
        else:
            print(
                f"[FAIL] Task 3: got stem={file_stem!r}, suffix={file_suffix!r}, "
                f"parent={parent_name!r}."
            )

        if found_log_names == []:
            print("[TODO] Task 4: Use logs_dir.glob('*.log') to collect sorted filenames.")
        elif found_log_names == ["billing.log", "gateway.log"]:
            print("[PASS] Task 4: glob('*.log') matched only the two .log files.")
        else:
            print(f"[FAIL] Task 4: Expected ['billing.log', 'gateway.log'], got {found_log_names!r}.")


if __name__ == "__main__":
    run_exercise()
