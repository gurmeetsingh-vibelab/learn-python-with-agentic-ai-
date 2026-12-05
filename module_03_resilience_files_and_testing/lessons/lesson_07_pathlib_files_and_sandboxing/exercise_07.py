"""Lesson 07 Exercise: Workspace Sandbox Validator & JSONL Audit Writer.

THE BIG PICTURE:
This is Step 1 of 3 in building the Resilient Log Agent (`project_resilient_log_agent`):
  - Step 1 (Lesson 07): Sandboxed `pathlib` checks & append-only `.jsonl` audit logs.
  - Step 2 (Lesson 08): Exception handling & bounded retries for flaky tools.
  - Step 3 (Lesson 09): Structured JSON logging & deterministic `unittest` doubles.

THE PROBLEM WE ARE SOLVING:
Agents need both read-side guardrails (`is_safe_path` to block `../` traversal) and
write-side durability (`append_jsonl_event` to record append-only `.jsonl` audit trails
without overwriting prior entries or crashing on missing parent directories).

HOW IT WORKS:
1. Replace `raise NotImplementedError(...)` inside `is_safe_path` and `append_jsonl_event`.
2. Run this file to verify each check, see a live scenario demo, and try the playground:
       python module_03_resilience_files_and_testing/lessons/lesson_07_pathlib_files_and_sandboxing/exercise_07.py
"""

import json
import sys
import tempfile
from pathlib import Path


def is_safe_path(sandbox_root: Path, target_path: str) -> bool:
    """Return True only if `(sandbox_root / target_path)` resolves strictly inside `sandbox_root`.

    Worked Examples:
    - `is_safe_path(root, "logs/today.log")` -> `True` (even if file doesn't exist yet!)
    - `is_safe_path(root, "../outside.txt")` -> `False` (escapes `root`)
    - `is_safe_path(root, "a/../../outside.txt")` -> `False` (nested `..` collapses outside `root`)

    Step-by-step hints:
    1. `root = sandbox_root.resolve()`                 # Canonicalize the sandbox root first.
    2. `candidate = (root / target_path).resolve()`    # Join with `/` and collapse `..`.
    3. `return candidate.is_relative_to(root)`         # True only if inside `root`.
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


def _run_live_demo_and_playground() -> None:
    """Run a quick live scenario using the learner's functions, then optional playground."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "agent_sandbox"
        root.mkdir()
        audit_file = root / "audit" / "events.jsonl"

        print("\n=== LIVE SCENARIO DEMO ===")
        for candidate in ("logs/app.log", "../secret.env"):
            allowed = is_safe_path(root, candidate)
            append_jsonl_event(audit_file, {"path": candidate, "allowed": allowed})
            print(f"  path={candidate!r:18} -> allowed={allowed}")
        print("Audit trail written:\n" + audit_file.read_text(encoding="utf-8").strip())

        if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
            print("\n=== INTERACTIVE PLAYGROUND (Enter for default, 'q' to quit) ===")
            while True:
                try:
                    raw = input("Test path [logs/today.log]: ").strip()
                except (EOFError, KeyboardInterrupt):
                    print("\nExiting playground.")
                    break
                if raw.lower() in {"q", "quit", "exit"}:
                    break
                target = raw or "logs/today.log"
                allowed = is_safe_path(root, target)
                append_jsonl_event(audit_file, {"path": target, "allowed": allowed})
                print(f"  is_safe_path -> {allowed} (logged to events.jsonl)")


def run_checks() -> None:
    """Self-test checks with friendly [PASS]/[FAIL]/[TODO] output."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "sandbox"
        root.mkdir()
        audit = root / "audit" / "events.jsonl"

        def check_safe_relative() -> None:
            assert is_safe_path(root, "logs/today.log") is True

        def check_block_parent_traversal() -> None:
            assert is_safe_path(root, "../outside.txt") is False

        def check_block_nested_traversal() -> None:
            assert is_safe_path(root, "a/../../outside.txt") is False

        def check_append_jsonl() -> None:
            append_jsonl_event(audit, {"step": 1, "tool": "read_log"})
            append_jsonl_event(audit, {"step": 2, "tool": "summarize"})
            lines = audit.read_text(encoding="utf-8").splitlines()
            assert len(lines) == 2
            assert json.loads(lines[0]) == {"step": 1, "tool": "read_log"}
            assert json.loads(lines[1]) == {"step": 2, "tool": "summarize"}

        checks = [
            ("Allow safe relative path", check_safe_relative),
            ("Block ../outside.txt traversal", check_block_parent_traversal),
            ("Block nested a/../../ traversal", check_block_nested_traversal),
            ("Append JSONL audit events", check_append_jsonl),
        ]

        passed = 0
        for name, fn in checks:
            try:
                fn()
                print(f"[PASS] {name}")
                passed += 1
            except NotImplementedError as exc:
                print(f"[TODO] {name}: {exc}")
                print("Hint: Complete the TODOs in is_safe_path() and append_jsonl_event(), then re-run.")
                sys.exit(1)
            except AssertionError as exc:
                print(f"[FAIL] {name}: assertion failed ({exc})")

        if passed != len(checks):
            sys.exit(1)

    print("All Lesson 07 checks passed!")
    _run_live_demo_and_playground()


if __name__ == "__main__":
    run_checks()
