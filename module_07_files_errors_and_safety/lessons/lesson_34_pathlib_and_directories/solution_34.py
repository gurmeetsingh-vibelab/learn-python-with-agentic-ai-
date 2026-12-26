"""Lesson 34 Solution: pathlib.Path & Directories."""

from pathlib import Path
from tempfile import TemporaryDirectory


def run_solution():
    with TemporaryDirectory() as tmp_name:
        root = Path(tmp_name)

        # Task 1: Build nested directories with / and .mkdir()
        logs_dir = root / "agent_ws" / "logs"
        logs_dir.mkdir(parents=True, exist_ok=True)

        # Task 2: Create two .log files and one .txt note
        (logs_dir / "billing.log").write_text("200 ok", encoding="utf-8")
        sample_file = logs_dir / "gateway.log"
        sample_file.write_text("503 timeout", encoding="utf-8")
        (logs_dir / "readme.txt").write_text("ignore me", encoding="utf-8")

        # Task 3: Extract Path metadata
        file_stem = sample_file.stem
        file_suffix = sample_file.suffix
        parent_name = sample_file.parent.name

        # Task 4: Find only .log files with .glob()
        found_log_names = sorted(p.name for p in logs_dir.glob("*.log"))

        # ================= CHECKS =================
        print("=== Lesson 34 Solution Checks ===")

        if logs_dir.exists() and logs_dir.is_dir() and logs_dir.name == "logs":
            print("[PASS] Task 1: Nested logs_dir created safely.")
        else:
            print(f"[FAIL] Task 1: logs_dir={logs_dir} does not exist as 'logs' directory.")

        expected_files = ["billing.log", "gateway.log", "readme.txt"]
        existing = [name for name in expected_files if (logs_dir / name).is_file()]
        if existing == expected_files:
            print("[PASS] Task 2: All three workspace files created.")
        else:
            print(f"[FAIL] Task 2: Expected {expected_files}, found {existing}.")

        if file_stem == "gateway" and file_suffix == ".log" and parent_name == "logs":
            print("[PASS] Task 3: Path metadata (.stem, .suffix, .parent.name) extracted correctly.")
        else:
            print(
                f"[FAIL] Task 3: got stem={file_stem!r}, suffix={file_suffix!r}, "
                f"parent={parent_name!r}."
            )

        if found_log_names == ["billing.log", "gateway.log"]:
            print("[PASS] Task 4: glob('*.log') matched only the two .log files.")
        else:
            print(f"[FAIL] Task 4: Expected ['billing.log', 'gateway.log'], got {found_log_names!r}.")


if __name__ == "__main__":
    run_solution()
