"""Sandboxed Self-Healing Log-Analysis Agent (Module 07 Project)."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory

from sandbox_tools import (
    TransientToolError,
    append_audit_event,
    list_log_files,
    load_audit_events,
    load_runbook_owners,
    read_sandboxed_file,
    run_with_backoff,
)

AUDIT_LOG_PATH = "audit/events.jsonl"


def build_sample_workspace(workspace_root):
    """Create a realistic isolated workspace with logs, CSV owners, and a symlink trap."""
    ws = Path(workspace_root)
    logs_dir = ws / "logs"
    runbooks_dir = ws / "runbooks"
    logs_dir.mkdir(parents=True, exist_ok=True)
    runbooks_dir.mkdir(parents=True, exist_ok=True)

    (logs_dir / "checkout.log").write_text(
        "INFO checkout booted\n"
        "ERROR 503 payment gateway timeout\n"
        "ERROR 502 upstream reset\n",
        encoding="utf-8",
    )
    (logs_dir / "auth.log").write_text(
        "INFO auth healthy\n"
        "WARN token nearing expiry\n",
        encoding="utf-8",
    )
    (runbooks_dir / "owners.csv").write_text(
        "service,owner\n"
        "checkout,payments-oncall\n"
        "auth,identity-oncall\n",
        encoding="utf-8",
    )

    # Create a secret OUTSIDE the workspace plus a symlink inside pointing to it.
    secret_file = ws.parent / "secret.env"
    secret_file.write_text("PROD_API_KEY=do-not-expose\n", encoding="utf-8")
    escape_link = logs_dir / "escape.log"
    escape_link.symlink_to(secret_file)


def execute_tool_call(workspace_root, tool_name, path_arg, step, audit_rel_path, flaky_once=False):
    """Run one sandboxed tool call with retries and append its audit record."""
    flaky_state = {"failed": False}

    def invoke(attempt):
        if flaky_once and not flaky_state["failed"]:
            flaky_state["failed"] = True
            raise TransientToolError(f"Temporary I/O glitch reading {path_arg!r} (attempt {attempt})")
        if tool_name == "list_logs":
            return list_log_files(workspace_root, path_arg)
        if tool_name == "read_file":
            return read_sandboxed_file(workspace_root, path_arg)
        if tool_name == "load_owners":
            return load_runbook_owners(workspace_root, path_arg)
        return f"Unknown tool: {tool_name}"

    obs = run_with_backoff(invoke, max_attempts=3, base_delay=0.005)
    event = {
        "step": step,
        "tool": tool_name,
        "path": path_arg,
        "ok": obs["ok"],
        "attempts": obs["attempts"],
        "error_type": obs.get("error_type"),
    }
    append_audit_event(workspace_root, audit_rel_path, event)
    return obs


def run_agent_demo(workspace_root):
    """Execute a full scripted log-analysis run inside workspace_root."""
    model_name = os.environ.get("AGENT_MODEL", "local-log-analyzer-v1")
    plan = [
        ("list_logs", "logs", False),
        ("read_file", "logs/checkout.log", True),
        ("read_file", "logs/auth.log", False),
        ("read_file", "logs/missing.log", False),
        ("read_file", "../secret.env", False),
        ("read_file", "/etc/passwd", False),
        ("read_file", "logs/escape.log", False),
        ("load_owners", "runbooks/owners.csv", False),
    ]

    observations = []
    error_lines = []
    blocked_attempts = 0
    recovered_retries = 0
    owners = {}

    for step, (tool_name, path_arg, flaky_once) in enumerate(plan, start=1):
        obs = execute_tool_call(
            workspace_root,
            tool_name,
            path_arg,
            step,
            AUDIT_LOG_PATH,
            flaky_once=flaky_once,
        )
        observations.append({"step": step, "tool": tool_name, "path": path_arg, **obs})

        if obs["ok"]:
            if obs["attempts"] > 1:
                recovered_retries += 1
            if tool_name == "read_file":
                found = [line for line in obs["data"].splitlines() if "ERROR" in line]
                for line in found:
                    error_lines.append({"file": path_arg, "line": line})
            elif tool_name == "load_owners":
                owners = obs["data"]
        elif obs.get("error_type") == "SandboxViolationError":
            blocked_attempts += 1

    audit_events = load_audit_events(workspace_root, AUDIT_LOG_PATH)
    return {
        "model": model_name,
        "steps_run": len(plan),
        "errors_found": error_lines,
        "blocked_attempts": blocked_attempts,
        "recovered_retries": recovered_retries,
        "owners": owners,
        "audit_count": len(audit_events),
        "observations": observations,
    }


def print_report(summary):
    """Display a clean console report of the agent run."""
    print(f"=== Sandboxed Log-Analysis Agent ({summary['model']}) ===")
    for obs in summary["observations"]:
        status = "OK" if obs["ok"] else obs.get("error_type", "ERROR")
        print(
            f"  Step {obs['step']}: {obs['tool']:<11} {obs['path']:<20} "
            f"-> {status} (attempts={obs['attempts']})"
        )

    print("\nSummary:")
    print(f"  Errors detected   : {len(summary['errors_found'])}")
    for item in summary["errors_found"]:
        print(f"    - [{item['file']}] {item['line']}")
    print(f"  Retries recovered : {summary['recovered_retries']}")
    print(f"  Blocked escapes   : {summary['blocked_attempts']}")
    print(f"  Audit JSONL lines : {summary['audit_count']}")
    print(f"  Owners loaded     : {summary['owners']}")


def main():
    with TemporaryDirectory() as tmp_name:
        workspace = Path(tmp_name) / "ops_workspace"
        build_sample_workspace(workspace)
        summary = run_agent_demo(workspace)
        print_report(summary)


if __name__ == "__main__":
    main()
