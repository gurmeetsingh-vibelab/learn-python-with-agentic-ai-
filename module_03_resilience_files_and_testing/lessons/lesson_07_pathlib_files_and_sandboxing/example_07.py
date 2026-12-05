"""Lesson 07 Example: pathlib, File I/O & Sandboxed Agent File Reader.

THE BIG PICTURE:
This is Step 1 of 3 in building the Resilient Log Agent (`project_resilient_log_agent`).
Before an agent can analyze logs or recover from errors, it needs safe, cross-platform
file I/O:
  - Step 1 (Lesson 07): Sandboxed `pathlib` reads & append-only `.jsonl` audit writes.
  - Step 2 (Lesson 08): Exception handling & bounded retries for flaky tools.
  - Step 3 (Lesson 09): Structured JSON logging & deterministic `unittest` doubles.

THE PROBLEM WE ARE SOLVING:
AI agents that read log files from disk can be tricked via prompt injection into reading
sensitive files outside their workspace (like `../secret.env` or `/etc/passwd`).
Part A shows how `pathlib.Path` and `open(..., "w"/"a", encoding="utf-8")` create and
append to log files inside a temporary workspace. Part B builds `safe_read_workspace_file()`
on top of that workspace to block path-traversal attacks before touching the disk.

Run this file:
    python module_03_resilience_files_and_testing/lessons/lesson_07_pathlib_files_and_sandboxing/example_07.py
"""

import sys
import tempfile
from pathlib import Path


def safe_read_workspace_file(sandbox_root: Path, requested_path: str) -> str:
    """Read a file ONLY if it resolves strictly inside `sandbox_root`."""
    # `.resolve()` collapses `.` and `..` segments into a single canonical absolute path.
    root = sandbox_root.resolve()
    # The `/` operator on `Path` joins segments cross-platform (`\` on Windows, `/` on POSIX).
    # Note: if `requested_path` is absolute (e.g. "/etc/passwd"), `root / requested_path`
    # discards `root`—which Security Gate 1 immediately catches!
    candidate = (root / requested_path).resolve()

    # Security Gate 1 (MUST run before `.exists()` so attackers cannot probe outside files):
    if not candidate.is_relative_to(root):
        return f"SECURITY BLOCKED: '{requested_path}' escapes workspace sandbox."

    # Gate 2: verify it exists AND is a regular file (not a directory, which raises IsADirectoryError).
    if not candidate.exists() or not candidate.is_file():
        return f"ERROR: File '{requested_path}' not found in workspace."

    # Always pass `encoding="utf-8"` so Windows does not default to legacy `cp1252`.
    return candidate.read_text(encoding="utf-8")


def interactive_sandbox(workspace: Path) -> None:
    """Let the learner test path-traversal and file-read queries interactively."""
    print("\n=== INTERACTIVE SANDBOX: TEST WORKSPACE FILE READS ===")
    print("Available inside workspace: app.log, logs/errors.log")
    print("Outside workspace (should be blocked!): ../secret.env")
    print("Press Enter for default ('app.log'), or type 'q' to quit.\n")

    while True:
        try:
            raw = input("Path to read [app.log]: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting interactive sandbox.")
            break

        if raw.lower() in {"q", "quit", "exit"}:
            print("Goodbye!")
            break
        target = raw or "app.log"
        print(" ->", safe_read_workspace_file(workspace, target).strip())


def main() -> None:
    # `with tempfile.TemporaryDirectory() as tmp:` is a context manager:
    # it creates a fresh OS temp folder and automatically deletes it when the `with` block exits.
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)  # Wrap the string path `tmp` in a `Path` object.
        workspace = base / "agent_workspace"
        workspace.mkdir()  # Create the sandbox folder inside `base`.

        # ------------------------------------------------------------------
        # PART A: pathlib & Log File Basics (Creating & Appending Logs)
        # ------------------------------------------------------------------
        print("=== PART A: PATHLIB & LOG FILE BASICS ===")
        log_path = workspace / "app.log"
        # `"w"` mode creates or overwrites from scratch; `with` auto-closes `f` even on error.
        with open(log_path, "w", encoding="utf-8") as f:
            f.write("2026-12-03 INFO Agent runtime started\n")
        # `"a"` mode appends to the end of the file without erasing earlier lines.
        with open(log_path, "a", encoding="utf-8") as f:
            f.write("2026-12-03 WARN High latency on upstream API\n")

        nested_dir = workspace / "logs"
        # `parents=True, exist_ok=True` creates missing folders safely without crashing.
        nested_dir.mkdir(parents=True, exist_ok=True)
        (nested_dir / "errors.log").write_text("2026-12-03 ERROR TimeoutError\n", encoding="utf-8")

        print("app.log exists?", log_path.exists())
        print("app.log contents:\n" + log_path.read_text(encoding="utf-8").strip())

        # ------------------------------------------------------------------
        # PART B: Sandboxed Agent Tool Blocking Path Traversal (../)
        # ------------------------------------------------------------------
        print("\n=== PART B: SANDBOXED AGENT FILE TOOL ===")
        # Place `secret.env` ONE directory OUTSIDE `workspace` (inside `base`).
        (base / "secret.env").write_text("API_KEY=super-secret-value\n", encoding="utf-8")

        print("1. Read app.log       ->", safe_read_workspace_file(workspace, "app.log").splitlines()[0])
        print("2. Read logs/errors   ->", safe_read_workspace_file(workspace, "logs/errors.log").strip())
        print("3. Read missing file  ->", safe_read_workspace_file(workspace, "other.log"))
        print("4. Read ../secret.env ->", safe_read_workspace_file(workspace, "../secret.env"))

        if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
            interactive_sandbox(workspace)


if __name__ == "__main__":
    main()
