"""Lesson 36 Solution: Workspace Sandboxing."""

from pathlib import Path
from tempfile import TemporaryDirectory


def is_safe_workspace_path(workspace_root, user_path):
    """Return True only if user_path resolves inside workspace_root."""
    root = Path(workspace_root).resolve()
    candidate = (root / user_path).resolve()
    return candidate.is_relative_to(root)


def read_sandboxed_text(workspace_root, user_path):
    """Return file text if safely inside workspace_root, else 'BLOCKED'."""
    if not is_safe_workspace_path(workspace_root, user_path):
        return "BLOCKED"
    target = (Path(workspace_root).resolve() / user_path).resolve()
    return target.read_text(encoding="utf-8")


def run_solution():
    with TemporaryDirectory() as tmp_name:
        base = Path(tmp_name)
        ws = base / "ws"
        (ws / "logs").mkdir(parents=True, exist_ok=True)
        (ws / "logs" / "ok.log").write_text("all clear", encoding="utf-8")

        outside = base / "outside.txt"
        outside.write_text("TOP SECRET", encoding="utf-8")

        escape_link = ws / "link.txt"
        escape_link.symlink_to(outside)

        # ================= CHECKS =================
        print("=== Lesson 36 Solution Checks ===")

        safe_ok = is_safe_workspace_path(ws, "logs/ok.log")
        safe_norm = is_safe_workspace_path(ws, "logs/../logs/ok.log")
        if safe_ok and safe_norm:
            print("[PASS] Task 1: Valid workspace paths are allowed.")
        else:
            print(f"[FAIL] Task 1: Expected True/True, got {safe_ok}/{safe_norm}.")

        blocked_dotdot = not is_safe_workspace_path(ws, "../outside.txt")
        blocked_abs = not is_safe_workspace_path(ws, "/etc/passwd")
        blocked_symlink = not is_safe_workspace_path(ws, "link.txt")
        if blocked_dotdot and blocked_abs and blocked_symlink:
            print("[PASS] Task 2: Blocked '../', '/etc/passwd', and symlink escapes.")
        else:
            print(
                f"[FAIL] Task 2: dotdot={blocked_dotdot}, abs={blocked_abs}, "
                f"symlink={blocked_symlink}."
            )

        good_read = read_sandboxed_text(ws, "logs/ok.log")
        bad_read = read_sandboxed_text(ws, "../outside.txt")
        if good_read == "all clear" and bad_read == "BLOCKED":
            print("[PASS] Task 3: Safe read returned content; traversal returned 'BLOCKED'.")
        else:
            print(f"[FAIL] Task 3: good_read={good_read!r}, bad_read={bad_read!r}.")


if __name__ == "__main__":
    run_solution()
