"""Lesson 36 Exercise: Workspace Sandboxing.

Complete each # TODO section so every escape attempt is blocked safely.
Run this file until every check at the bottom prints [PASS]!
"""

from pathlib import Path
from tempfile import TemporaryDirectory


def is_safe_workspace_path(workspace_root, user_path):
    """Return True only if user_path resolves inside workspace_root."""
    # TODO:
    #   1. Convert workspace_root to a resolved Path (`root`)
    #   2. Resolve `(root / user_path).resolve()` into `candidate`
    #   3. Return candidate.is_relative_to(root)
    return False


def read_sandboxed_text(workspace_root, user_path):
    """Return file text if safely inside workspace_root, else 'BLOCKED'."""
    # TODO:
    #   1. If not is_safe_workspace_path(workspace_root, user_path), return "BLOCKED"
    #   2. Otherwise resolve the target and return target.read_text(encoding="utf-8")
    return ""


def run_exercise():
    with TemporaryDirectory() as tmp_name:
        base = Path(tmp_name)
        ws = base / "ws"
        (ws / "logs").mkdir(parents=True, exist_ok=True)
        (ws / "logs" / "ok.log").write_text("all clear", encoding="utf-8")

        outside = base / "outside.txt"
        outside.write_text("TOP SECRET", encoding="utf-8")

        escape_link = ws / "link.txt"
        escape_link.symlink_to(outside)

        # ================= CHECKS (do not edit below) =================
        print("=== Lesson 36 Exercise Checks ===")

        safe_ok = is_safe_workspace_path(ws, "logs/ok.log")
        safe_norm = is_safe_workspace_path(ws, "logs/../logs/ok.log")
        if not safe_ok and not safe_norm:
            print("[TODO] Task 1: Implement is_safe_workspace_path() using .resolve() and .is_relative_to().")
        elif safe_ok and safe_norm:
            print("[PASS] Task 1: Valid workspace paths are allowed.")
        else:
            print(f"[FAIL] Task 1: Expected True/True, got {safe_ok}/{safe_norm}.")

        blocked_dotdot = not is_safe_workspace_path(ws, "../outside.txt")
        blocked_abs = not is_safe_workspace_path(ws, "/etc/passwd")
        blocked_symlink = not is_safe_workspace_path(ws, "link.txt")
        if not safe_ok and not safe_norm:
            print("[TODO] Task 2: Finish Task 1 first so valid paths return True and escapes return False.")
        elif blocked_dotdot and blocked_abs and blocked_symlink:
            print("[PASS] Task 2: Blocked '../', '/etc/passwd', and symlink escapes.")
        else:
            print(
                f"[FAIL] Task 2: dotdot={blocked_dotdot}, abs={blocked_abs}, "
                f"symlink={blocked_symlink}."
            )

        good_read = read_sandboxed_text(ws, "logs/ok.log")
        bad_read = read_sandboxed_text(ws, "../outside.txt")
        if good_read == "" and bad_read == "":
            print("[TODO] Task 3: Implement read_sandboxed_text().")
        elif good_read == "all clear" and bad_read == "BLOCKED":
            print("[PASS] Task 3: Safe read returned content; traversal returned 'BLOCKED'.")
        else:
            print(f"[FAIL] Task 3: good_read={good_read!r}, bad_read={bad_read!r}.")


if __name__ == "__main__":
    run_exercise()
