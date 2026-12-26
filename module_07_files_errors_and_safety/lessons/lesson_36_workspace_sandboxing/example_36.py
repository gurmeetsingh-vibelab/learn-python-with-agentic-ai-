"""Lesson 36 Example: Workspace Sandboxing Against Path Traversal & Symlinks."""

from pathlib import Path
from tempfile import TemporaryDirectory


def resolve_safe_path(workspace_root, requested_path):
    """Resolve requested_path and block any escape outside workspace_root."""
    root = Path(workspace_root).resolve()
    candidate = (root / requested_path).resolve()
    if not candidate.is_relative_to(root):
        return None
    return candidate


def check_request(workspace_root, label, requested_path):
    """Test one path request and print whether the sandbox allows or blocks it."""
    safe = resolve_safe_path(workspace_root, requested_path)
    if safe is None:
        print(f"[BLOCKED] {label:<20} -> {requested_path!r}")
    else:
        rel = safe.relative_to(Path(workspace_root).resolve())
        print(f"[ALLOWED] {label:<20} -> {rel}")


def main():
    print("=== Lesson 36: Workspace Sandbox Demo ===")

    with TemporaryDirectory() as tmp_name:
        base = Path(tmp_name)
        workspace = base / "agent_workspace"
        logs_dir = workspace / "logs"
        logs_dir.mkdir(parents=True, exist_ok=True)

        # Legitimate file inside the workspace
        app_log = logs_dir / "app.log"
        app_log.write_text("503 timeout\n", encoding="utf-8")

        # Sensitive file OUTSIDE the workspace
        secret_file = base / "secret_tokens.txt"
        secret_file.write_text("DO_NOT_READ=super-secret\n", encoding="utf-8")

        # Symlink INSIDE workspace pointing OUTSIDE to secret_file
        escape_link = workspace / "sneaky_link.txt"
        escape_link.symlink_to(secret_file)

        check_request(workspace, "Normal log", "logs/app.log")
        check_request(workspace, "Normalized inside", "logs/../logs/app.log")
        check_request(workspace, "Parent traversal", "../secret_tokens.txt")
        check_request(workspace, "Deep traversal", "logs/../../secret_tokens.txt")
        check_request(workspace, "Absolute path", "/etc/passwd")
        check_request(workspace, "Symlink escape", "sneaky_link.txt")


if __name__ == "__main__":
    main()
