"""Lesson 07 Exercise: Workspace Sandbox Validator & JSONL Audit Writer.

WHAT WE ARE BUILDING:
Two foundational file-safety helpers used by production AI agents:
  1. `is_safe_path(sandbox_root, target_path)` -> bool: verifies that a requested
     relative path stays strictly inside `sandbox_root`.
  2. `append_jsonl_event(log_file, event)` -> None: creates missing parent folders
     and appends one JSON-encoded event line to a `.jsonl` audit log.

WHY IT MATTERS:
Agents need both read-side guardrails (blocking `../` traversal) and write-side
durability (append-only `.jsonl` audit trails that never overwrite prior records).

HOW IT WORKS:
1. Replace `raise NotImplementedError(...)` inside `is_safe_path` and `append_jsonl_event`.
2. Run this file to verify against the built-in `assert` self-checks:
       python module_03_resilience_files_and_testing/lessons/lesson_07_pathlib_files_and_sandboxing/exercise_07.py
"""

import json
import tempfile
from pathlib import Path


def is_safe_path(sandbox_root: Path, target_path: str) -> bool:
    """Return True only if `(sandbox_root / target_path)` resolves strictly inside `sandbox_root`.

    Worked Examples:
    - `is_safe_path(root, "logs/today.log")` -> `True` (even if file doesn't exist yet!)
    - `is_safe_path(root, "../outside.txt")` -> `False` (escapes `root`)
    - `is_safe_path(root, "a/../../outside.txt")` -> `False` (nested `..` collapses outside `root`)

    Step-by-step hints:
    1. `root = sandbox_root.resolve()`          # Canonicalize the sandbox root first.
    2. `candidate = (root / target_path).resolve()`  # Join with `/` and collapse `..`.
    3. `return candidate.is_relative_to(root)` # Check containment; works even if file doesn't exist.
    """
    # TODO: Implement is_safe_path
    raise NotImplementedError("Implement is_safe_path()")


def append_jsonl_event(log_file: Path, event: dict[str, object]) -> None:
    """Append `event` as one JSON line (`{...}\\n`) to `log_file`.

    Syntax notes:
    - `dict[str, object]` means a dictionary with string keys and any value type.
    - `-> None` means this function mutates the disk file and returns nothing.

    Step-by-step hints:
    1. Ensure parent folder(s) exist without crashing if already present:
       `log_file.parent.mkdir(parents=True, exist_ok=True)`
    2. Open `log_file` in append `"a"` mode with `encoding="utf-8"` inside a `with` block:
       `with open(log_file, "a", encoding="utf-8") as f:`
    3. Serialize `event` to a JSON string and add a trailing newline:
       `f.write(json.dumps(event) + "\\n")`
    """
    # TODO: Implement append_jsonl_event
    raise NotImplementedError("Implement append_jsonl_event()")


def run_checks() -> None:
    """Self-test checks: `is True` / `is False` checks exact boolean identity."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "sandbox"
        root.mkdir()
        assert is_safe_path(root, "logs/today.log") is True
        assert is_safe_path(root, "../outside.txt") is False
        assert is_safe_path(root, "a/../../outside.txt") is False

        audit = root / "audit" / "events.jsonl"
        append_jsonl_event(audit, {"step": 1, "tool": "read_log"})
        append_jsonl_event(audit, {"step": 2, "tool": "summarize"})
        # `.splitlines()` splits file text on line breaks into a list of individual JSON strings.
        lines = audit.read_text(encoding="utf-8").splitlines()
        assert len(lines) == 2
        assert json.loads(lines[0]) == {"step": 1, "tool": "read_log"}
        assert json.loads(lines[1]) == {"step": 2, "tool": "summarize"}
    print("All Lesson 07 checks passed!")


if __name__ == "__main__":
    run_checks()
