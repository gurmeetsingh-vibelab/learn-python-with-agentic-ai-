"""Lesson 07 Example: pathlib & File I/O -> Sandboxed Agent File Reader.

Run this file:
    python module_03_resilience_files_and_testing/lessons/lesson_07_pathlib_files_and_sandboxing/example_07.py
"""

import tempfile
from pathlib import Path


def safe_read_workspace_file(sandbox_root: Path, requested_path: str) -> str:
    """Read a file ONLY if it resolves strictly inside `sandbox_root`."""
    root = sandbox_root.resolve()
    candidate = (root / requested_path).resolve()

    if not candidate.is_relative_to(root):
        return f"SECURITY BLOCKED: '{requested_path}' escapes workspace sandbox."

    if not candidate.exists() or not candidate.is_file():
        return f"ERROR: File '{requested_path}' not found in workspace."

    return candidate.read_text(encoding="utf-8")


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)

        # ------------------------------------------------------------------
        # PART A: Simple Python File & pathlib Basics
        # ------------------------------------------------------------------
        print("=== PART A: SIMPLE PATHLIB & FILE BASICS ===")
        notes_path = base / "hello.txt"
        with open(notes_path, "w", encoding="utf-8") as f:
            f.write("Line 1: Python file basics\n")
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
        (base / "secret.env").write_text("API_KEY=super-secret-value\n", encoding="utf-8")

        print("Read app.log ->", safe_read_workspace_file(workspace, "app.log").strip())
        print("Read missing ->", safe_read_workspace_file(workspace, "other.log"))
        print("Read ../secret.env ->", safe_read_workspace_file(workspace, "../secret.env"))


if __name__ == "__main__":
    main()
