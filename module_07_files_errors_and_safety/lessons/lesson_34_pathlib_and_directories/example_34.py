"""Lesson 34 Example: Cross-Platform Agent Workspaces with pathlib.Path."""

from pathlib import Path
from tempfile import TemporaryDirectory


def inspect_path(file_path):
    """Print key metadata properties of a Path object."""
    print(f"  path   : {file_path.name}")
    print(f"  stem   : {file_path.stem}")
    print(f"  suffix : {file_path.suffix}")
    print(f"  parent : {file_path.parent.name}")


def main():
    print("=== Lesson 34: pathlib Workspace Demo ===")

    with TemporaryDirectory() as tmp_name:
        workspace = Path(tmp_name) / "ops_agent_ws"
        logs_dir = workspace / "logs"
        runbooks_dir = workspace / "runbooks"
        reports_dir = workspace / "reports"

        for folder in (logs_dir, runbooks_dir, reports_dir):
            folder.mkdir(parents=True, exist_ok=True)

        api_log = logs_dir / "api_errors.log"
        auth_log = logs_dir / "auth_audit.log"
        runbook = runbooks_dir / "error_503.md"

        api_log.write_text("503 checkout timeout\n", encoding="utf-8")
        auth_log.write_text("200 login ok\n", encoding="utf-8")
        runbook.write_text("# 503 Runbook\nCheck upstream health.\n", encoding="utf-8")

        print(f"logs_dir exists? {logs_dir.exists()} | is_dir? {logs_dir.is_dir()}")
        print(f"api_log is_file? {api_log.is_file()} | is_dir? {api_log.is_dir()}")

        print("\nMetadata for api_log:")
        inspect_path(api_log)

        log_files = sorted(logs_dir.glob("*.log"))
        print("\nAll .log files in logs/:")
        for item in log_files:
            print(f"  - {item.name}")

        all_md = sorted(workspace.glob("**/*.md"))
        print("\nAll .md files anywhere in workspace:")
        for item in all_md:
            print(f"  - {item.relative_to(workspace)}")

        print("\nLeaving TemporaryDirectory block now (auto-cleanup)...")
        saved_workspace = workspace

    print(f"Workspace still exists after exit? {saved_workspace.exists()}")


if __name__ == "__main__":
    main()
