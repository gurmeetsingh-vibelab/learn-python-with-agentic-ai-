"""Module 03 Project: Self-Healing File-Ops & Log-Analysis Agent."""

import json
import tempfile
from pathlib import Path
from typing import Callable


class SandboxSecurityError(PermissionError):
    """Raised when a requested path escapes the allowed sandbox root."""


def resolve_sandbox_path(sandbox_root: Path, requested_path: str) -> Path:
    """Resolve `requested_path` inside `sandbox_root`, raising on traversal escape."""
    root = sandbox_root.resolve()
    candidate = (root / requested_path).resolve()
    if not candidate.is_relative_to(root):
        raise SandboxSecurityError(f"Path '{requested_path}' escapes sandbox '{root}'")
    return candidate


def append_audit_record(audit_path: Path, record: dict[str, object]) -> None:
    """Append one structured JSON record to the `.jsonl` audit log."""
    audit_path.parent.mkdir(parents=True, exist_ok=True)
    with open(audit_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")


def read_file_with_retry(
    path: Path,
    reader: Callable[[Path], str] | None = None,
    max_attempts: int = 3,
) -> str:
    """Read `path` with bounded retries for transient TimeoutError/OSError."""
    read_fn = reader or (lambda p: p.read_text(encoding="utf-8"))
    last_err = ""
    for _ in range(max_attempts):
        try:
            return read_fn(path)
        except TimeoutError as exc:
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
            safe_path = resolve_sandbox_path(sandbox_root, rel_path)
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
            reports.append({"file": rel_path, "status": "blocked", "error": str(exc)})
            append_audit_record(audit_file, {"step": step, "file": rel_path, "status": "blocked"})
        except Exception as exc:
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
