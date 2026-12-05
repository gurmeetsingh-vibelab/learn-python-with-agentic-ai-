"""Lesson 07 Example: pathlib, File I/O & Sandboxed Agent File Reader.

WHAT WE ARE BUILDING:
A two-part demonstration:
  - Part A: Safe cross-platform file creation, writing (`"w"`), appending (`"a"`),
            and reading inside a self-cleaning `tempfile.TemporaryDirectory()`.
  - Part B: A sandboxed `safe_read_workspace_file()` tool that blocks path-traversal
            attacks (`../secret.env`, `/etc/passwd`) before touching the disk.

WHY IT MATTERS:
AI agents that read files from disk can be tricked via prompt injection into reading
sensitive files outside their workspace (like `.env` or SSH keys). Canonicalizing
paths with `.resolve()` and checking `.is_relative_to(root)` guarantees the tool can
never escape its designated sandbox.

HOW IT WORKS:
1. `sandbox_root.resolve()` and `(root / requested_path).resolve()` collapse all
   `.` and `..` segments into single canonical absolute paths.
2. Security Gate 1 checks `candidate.is_relative_to(root)` BEFORE checking `.exists()`.
3. Gate 2 checks `candidate.exists()` and `candidate.is_file()` to return clean
   error strings instead of crashing with `FileNotFoundError` or `IsADirectoryError`.

Run this file:
    python module_03_resilience_files_and_testing/lessons/lesson_07_pathlib_files_and_sandboxing/example_07.py
"""

import tempfile
from pathlib import Path


def safe_read_workspace_file(sandbox_root: Path, requested_path: str) -> str:
    """Read a file ONLY if it resolves strictly inside `sandbox_root`."""
    # `.resolve()` collapses `.` and `..` segments into a single true absolute path.
    root = sandbox_root.resolve()
    # The `/` operator on a `Path` joins path segments cross-platform (Windows `\` or POSIX `/`).
    # Note: if `requested_path` is absolute (like "/etc/passwd"), `root / requested_path`
    # discards `root`—which Gate 1 immediately catches!
    candidate = (root / requested_path).resolve()

    # Security Gate 1 (MUST run before `.exists()` so attackers cannot probe outside files):
    if not candidate.is_relative_to(root):
        return f"SECURITY BLOCKED: '{requested_path}' escapes workspace sandbox."

    # Gate 2: verify it exists AND is a regular file (not a directory, which raises IsADirectoryError).
    if not candidate.exists() or not candidate.is_file():
        return f"ERROR: File '{requested_path}' not found in workspace."

    # Always pass `encoding="utf-8"` so Windows does not default to legacy `cp1252`.
    return candidate.read_text(encoding="utf-8")


def main() -> None:
    # `with tempfile.TemporaryDirectory() as tmp:` is a context manager:
    # it creates a fresh OS temp folder and automatically deletes it when the `with` block exits.
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)  # Wrap the string path `tmp` in a `Path` object.

        # ------------------------------------------------------------------
        # PART A: Simple Python File & pathlib Basics
        # ------------------------------------------------------------------
        print("=== PART A: SIMPLE PATHLIB & FILE BASICS ===")
        notes_path = base / "hello.txt"
        # `"w"` mode creates or overwrites from scratch; `with` auto-closes `f` even on error.
        with open(notes_path, "w", encoding="utf-8") as f:
            f.write("Line 1: Python file basics\n")
        # `"a"` mode appends to the end of the file without erasing earlier lines.
        with open(notes_path, "a", encoding="utf-8") as f:
            f.write("Line 2: Appended safely\n")

        print("File exists?", notes_path.exists())
        print("Contents:\n" + notes_path.read_text(encoding="utf-8"))

        # ------------------------------------------------------------------
        # PART B: Sandboxed Agent Tool Blocking Path Traversal (../)
        # ------------------------------------------------------------------
        print("=== PART B: SANDBOXED AGENT FILE TOOL ===")
        workspace = base / "agent_workspace"
        workspace.mkdir()  # Create the sandbox folder inside `base`.
        (workspace / "app.log").write_text("2026-12-03 INFO Service OK\n", encoding="utf-8")
        # Place `secret.env` ONE directory OUTSIDE `workspace` (inside `base`).
        (base / "secret.env").write_text("API_KEY=super-secret-value\n", encoding="utf-8")

        print("Read app.log ->", safe_read_workspace_file(workspace, "app.log").strip())
        print("Read missing ->", safe_read_workspace_file(workspace, "other.log"))
        print("Read ../secret.env ->", safe_read_workspace_file(workspace, "../secret.env"))


if __name__ == "__main__":
    main()
