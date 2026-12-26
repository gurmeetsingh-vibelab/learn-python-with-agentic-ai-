"""Sandboxed file, CSV, JSONL, and retry tools for the Module 07 project."""

import csv
import json
import time
from pathlib import Path


class ToolError(Exception):
    """Base error raised when an agent tool cannot complete a request."""


class SandboxViolationError(ToolError):
    """Raised when a requested path escapes the allowed workspace directory."""


class TransientToolError(ToolError):
    """Raised for temporary failures that are safe to retry with backoff."""


def resolve_in_workspace(workspace_root, requested_path):
    """Resolve requested_path and guarantee it stays inside workspace_root."""
    root = Path(workspace_root).resolve()
    raw = str(requested_path).strip()
    if raw == "":
        raise ToolError("Requested path cannot be empty.")
    candidate = (root / raw).resolve()
    if not candidate.is_relative_to(root):
        raise SandboxViolationError(f"Blocked path escape attempt: {requested_path!r}")
    return candidate


def list_log_files(workspace_root, subdir="logs"):
    """Return sorted relative POSIX paths for .log files inside subdir."""
    folder = resolve_in_workspace(workspace_root, subdir)
    if not folder.exists() or not folder.is_dir():
        raise ToolError(f"Log directory not found: {subdir!r}")
    root = Path(workspace_root).resolve()
    return sorted(p.relative_to(root).as_posix() for p in folder.glob("*.log") if p.is_file())


def read_sandboxed_file(workspace_root, requested_path):
    """Safely read a UTF-8 file inside workspace_root."""
    target = resolve_in_workspace(workspace_root, requested_path)
    if not target.exists():
        raise ToolError(f"File not found: {requested_path!r}")
    if not target.is_file():
        raise ToolError(f"Path is not a file: {requested_path!r}")
    return target.read_text(encoding="utf-8")


def load_runbook_owners(workspace_root, csv_rel_path):
    """Load service -> owner mappings from a sandboxed CSV file."""
    target = resolve_in_workspace(workspace_root, csv_rel_path)
    if not target.is_file():
        raise ToolError(f"CSV file not found: {csv_rel_path!r}")
    owners = {}
    with open(target, "r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            owners[row["service"]] = row["owner"]
    return owners


def append_audit_event(workspace_root, audit_rel_path, event):
    """Append one structured JSON event line to a sandboxed .jsonl audit log."""
    target = resolve_in_workspace(workspace_root, audit_rel_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with open(target, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(event) + "\n")
    return target


def load_audit_events(workspace_root, audit_rel_path):
    """Load all JSON records from a sandboxed .jsonl audit log."""
    target = resolve_in_workspace(workspace_root, audit_rel_path)
    if not target.is_file():
        return []
    events = []
    with open(target, "r", encoding="utf-8") as handle:
        for line in handle:
            cleaned = line.strip()
            if cleaned:
                events.append(json.loads(cleaned))
    return events


def run_with_backoff(action, max_attempts=3, base_delay=0.01):
    """Retry TransientToolError with exponential backoff.

    Security errors (SandboxViolationError) and permanent ToolError failures
    are returned immediately without retrying.
    """
    for attempt in range(1, max_attempts + 1):
        try:
            data = action(attempt)
        except TransientToolError as exc:
            if attempt == max_attempts:
                return {
                    "ok": False,
                    "error_type": "TransientToolError",
                    "attempts": attempt,
                    "message": str(exc),
                }
            delay = base_delay * (2 ** (attempt - 1))
            time.sleep(delay)
        except SandboxViolationError as exc:
            return {
                "ok": False,
                "error_type": "SandboxViolationError",
                "attempts": attempt,
                "message": str(exc),
            }
        except ToolError as exc:
            return {
                "ok": False,
                "error_type": "ToolError",
                "attempts": attempt,
                "message": str(exc),
            }
        else:
            return {"ok": True, "attempts": attempt, "data": data}
