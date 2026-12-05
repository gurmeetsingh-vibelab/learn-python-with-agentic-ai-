"""Module 03 Project: Self-Healing File-Ops & Log-Analysis Agent.

Combines Lessons 07–09 into a production-style resilient log-analysis agent:
  - Lesson 07: `pathlib.Path.resolve()` + `.is_relative_to()` workspace sandboxing
               and append-only `.jsonl` audit logging.
  - Lesson 08: Bounded retry loop (`read_file_with_retry`) for transient `TimeoutError`
               failures and fail-fast handling for `SandboxSecurityError` / `FileNotFoundError`.
  - Lesson 09: Structured audit records and dependency-injected `reader` callable for
               deterministic `unittest` verification.
"""

import json
import tempfile
from pathlib import Path
from typing import Callable


class SandboxSecurityError(PermissionError):
    """Raised when a requested path escapes the allowed sandbox root."""


def resolve_sandbox_path(sandbox_root: Path, requested_path: str) -> Path:
    """Resolve `requested_path` inside `sandbox_root`, raising on traversal escape."""
    # Canonicalize both root and candidate before touching the filesystem.
    root = sandbox_root.resolve()
    candidate = (root / requested_path).resolve()
    if not candidate.is_relative_to(root):
        raise SandboxSecurityError(f"Path '{requested_path}' escapes sandbox '{root}'")
    return candidate


def append_audit_record(audit_path: Path, record: dict[str, object]) -> None:
    """Append one structured JSON record to the `.jsonl` audit log."""
    # Create missing parent directories safely without failing if they already exist.
    audit_path.parent.mkdir(parents=True, exist_ok=True)
    # `"a"` mode appends one independent JSON line per call, preserving prior audit entries.
    with open(audit_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")


def read_file_with_retry(
    path: Path,
    reader: Callable[[Path], str] | None = None,
    max_attempts: int = 3,
) -> str:
    """Read `path` with bounded retries for transient TimeoutError."""
    # Allow dependency injection of a fake `reader` in unit tests; default to UTF-8 disk read.
    read_fn = reader or (lambda p: p.read_text(encoding="utf-8"))
    last_err = ""
    for _ in range(max_attempts):
        try:
            return read_fn(path)
        except TimeoutError as exc:
            # Capture the latest transient error message and try again up to `max_attempts`.
            last_err = str(exc)
    raise TimeoutError(f"Failed reading '{path.name}' after {max_attempts} attempts: {last_err}")


def analyze_log_text(log_text: str) -> dict[str, object]:
    """Count ERROR and WARNING lines and extract sample error messages."""
    lines = [line.strip() for line in log_text.splitlines() if line.strip()]
    errors = [line for line in lines if "ERROR" in line]
    warnings = [line for line in lines if "WARNING" in line]
    return {
        "total_lines": len(lines),
        "error_count": len(errors),
        "warning_count": len(warnings),
        "sample_errors": errors[:3],
    }


def run_log_agent(
    sandbox_root: Path,
    target_files: list[str],
    audit_file: Path,
    reader: Callable[[Path], str] | None = None,
    max_attempts: int = 3,
) -> list[dict[str, object]]:
    """Inspect each requested log file safely, retrying transient errors and logging all steps."""
    reports: list[dict[str, object]] = []

    for step, rel_path in enumerate(target_files, start=1):
        try:
            # Gate 1: Verify path stays inside `sandbox_root` before checking `.exists()`.
            safe_path = resolve_sandbox_path(sandbox_root, rel_path)
            # Gate 2: Ensure target exists and is a regular file (not a directory).
            if not safe_path.exists() or not safe_path.is_file():
                raise FileNotFoundError(f"Missing log file: '{rel_path}'")

            content = read_file_with_retry(safe_path, reader=reader, max_attempts=max_attempts)
            summary = analyze_log_text(content)
            reports.append({"file": rel_path, "status": "ok", "summary": summary})
            append_audit_record(
                audit_file,
                {"step": step, "file": rel_path, "status": "ok", "errors": summary["error_count"]},
            )
        except SandboxSecurityError as exc:
            # Specific security handler must come before `except Exception` so it is not swallowed.
            reports.append({"file": rel_path, "status": "blocked", "error": str(exc)})
            append_audit_record(audit_file, {"step": step, "file": rel_path, "status": "blocked"})
        except Exception as exc:
            # Preserve exception class name (`type(exc).__name__`) for diagnostics without crashing.
            reports.append({"file": rel_path, "status": "error", "error": f"{type(exc).__name__}: {exc}"})
            append_audit_record(
                audit_file,
                {"step": step, "file": rel_path, "status": "error", "detail": str(exc)},
            )

    return reports


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        workspace = base / "logs_sandbox"
        workspace.mkdir()
        (workspace / "api.log").write_text(
            "INFO Startup complete\nWARNING Cache miss spike\nERROR 503 Checkout timeout\n",
            encoding="utf-8",
        )
        (base / "secrets.txt").write_text("SECRET=do-not-leak\n", encoding="utf-8")
        audit_path = workspace / "audit.jsonl"

        results = run_log_agent(
            sandbox_root=workspace,
            target_files=["api.log", "missing.log", "../secrets.txt"],
            audit_file=audit_path,
        )

        print("=== LOG AGENT REPORTS ===")
        for item in results:
            print(" ", item)

        print("\n=== AUDIT JSONL ===")
        print(audit_path.read_text(encoding="utf-8").strip())


if __name__ == "__main__":
    main()
