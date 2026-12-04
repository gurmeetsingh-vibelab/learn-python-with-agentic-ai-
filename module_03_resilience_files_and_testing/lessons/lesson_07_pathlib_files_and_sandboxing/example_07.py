"""Lesson 07 Example: pathlib & File I/O -> Sandboxed Agent File Reader.

What this script demonstrates:
- Part A: `tempfile.TemporaryDirectory()`, `pathlib.Path` `/` path joining, and
          `with open(..., "w"/"a", encoding="utf-8")` automatic file closing.
- Part B: Canonical path resolution (`.resolve()`) and `.is_relative_to(root)`
          to block `../` path-traversal attacks in an AI agent file tool.

Run this file:
    python module_03_resilience_files_and_testing/lessons/lesson_07_pathlib_files_and_sandboxing/example_07.py
"""

import tempfile
from pathlib import Path


def safe_read_workspace_file(sandbox_root: Path, requested_path: str) -> str:
    """Read a file ONLY if it resolves strictly inside `sandbox_root`."""
    # `.resolve()` collapses `.` and `..` segments into a single true absolute path
    root = sandbox_root.resolve()
    candidate = (root / requested_path).resolve()  # `/` joins path segments cross-platform

    # Security Gate 1 (MUST run before `.exists()`): verify path stays inside `root`
    if not candidate.is_relative_to(root):
        return f"SECURITY BLOCKED: '{requested_path}' escapes workspace sandbox."

    # Gate 2: verify it exists AND is a regular file (not a directory!)
    if not candidate.exists() or not candidate.is_file():
        return f"ERROR: File '{requested_path}' not found in workspace."

    return candidate.read_text(encoding="utf-8")


def main() -> None:
    # `TemporaryDirectory()` creates a clean temp folder and auto-deletes it after `with` exits
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)

        # ------------------------------------------------------------------
        # PART A: Simple Python File & pathlib Basics
        # ------------------------------------------------------------------
        print("=== PART A: SIMPLE PATHLIB & FILE BASICS ===")
        notes_path = base / "hello.txt"
        # `"w"` mode creates/overwrites; `with` auto-closes `f` even if an error happens
        with open(notes_path, "w", encoding="utf-8") as f:
            f.write("Line 1: Python file basics\n")
        # `"a"` mode appends at the end without erasing existing contents
        with open(notes_path, "a", encoding="utf-8") as f:
            f.write("Line 2: Appended safely\n")

        print("File exists?", notes_path.exists())
        print("Contents:\n" + notes_path.read_text(encoding="utf-8"))

        # ------------------------------------------------------------------
        # PART B: Sandboxed Agent Tool Blocking Path Traversal (../)
        # ------------------------------------------------------------------
        print("=== PART B: SANDBOXED AGENT FILE TOOL ===")
        workspace = base / "agent_workspace"
        workspace.mkdir()
        (workspace / "app.log").write_text("2026-12-03 INFO Service OK\n", encoding="utf-8")
        # Place `secret.env` ONE directory OUTSIDE `workspace` (inside `base`)
        (base / "secret.env").write_text("API_KEY=super-secret-value\n", encoding="utf-8")

        print("Read app.log ->", safe_read_workspace_file(workspace, "app.log").strip())
        print("Read missing ->", safe_read_workspace_file(workspace, "other.log"))
        print("Read ../secret.env ->", safe_read_workspace_file(workspace, "../secret.env"))


if __name__ == "__main__":
    main()
