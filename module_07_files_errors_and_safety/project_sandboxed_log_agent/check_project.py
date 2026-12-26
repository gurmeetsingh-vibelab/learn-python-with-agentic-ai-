"""Automated verification checks for project_sandboxed_log_agent."""

import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

PROJECT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_DIR))

import log_agent
import sandbox_tools

failures = 0


def check(condition, label, detail=""):
    global failures
    if condition:
        print(f"[PASS] {label}")
    else:
        failures += 1
        suffix = f" ({detail})" if detail else ""
        print(f"[FAIL] {label}{suffix}")


def main():
    print("=== Checking project_sandboxed_log_agent ===")
    before_files = sorted(p.name for p in PROJECT_DIR.iterdir())

    # 1. Direct sandbox & retry unit checks inside TemporaryDirectory
    with TemporaryDirectory() as tmp_name:
        ws = Path(tmp_name) / "ws"
        log_agent.build_sample_workspace(ws)

        # Valid read
        text = sandbox_tools.read_sandboxed_file(ws, "logs/auth.log")
        check("INFO auth healthy" in text, "Allows valid workspace file read")

        # Normalized internal path
        text_norm = sandbox_tools.read_sandboxed_file(ws, "logs/../logs/auth.log")
        check(text_norm == text, "Allows normalized path staying inside workspace")

        # Traversal, absolute, and symlink escapes raise SandboxViolationError
        for bad_path in ("../secret.env", "logs/../../secret.env", "/etc/passwd", "logs/escape.log"):
            try:
                sandbox_tools.read_sandboxed_file(ws, bad_path)
            except sandbox_tools.SandboxViolationError:
                check(True, f"Blocks escape attempt {bad_path!r}")
            else:
                check(False, f"Blocks escape attempt {bad_path!r}", "Did not raise SandboxViolationError")

        # Transient error retries and recovers
        state = {"count": 0}

        def flaky(attempt):
            state["count"] += 1
            if attempt < 2:
                raise sandbox_tools.TransientToolError("temporary blip")
            return "ok"

        retry_obs = sandbox_tools.run_with_backoff(flaky, max_attempts=3, base_delay=0.001)
        check(
            retry_obs == {"ok": True, "attempts": 2, "data": "ok"},
            "Retries TransientToolError and succeeds on attempt 2",
            str(retry_obs),
        )

        # Security error is NEVER retried
        sec_obs = sandbox_tools.run_with_backoff(
            lambda _n: sandbox_tools.read_sandboxed_file(ws, "../secret.env"),
            max_attempts=3,
            base_delay=0.001,
        )
        check(
            sec_obs["ok"] is False
            and sec_obs["error_type"] == "SandboxViolationError"
            and sec_obs["attempts"] == 1,
            "Never retries SandboxViolationError (attempts == 1)",
            str(sec_obs),
        )

        # Full agent run + JSONL audit log verification
        summary = log_agent.run_agent_demo(ws)
        check(summary["steps_run"] == 8, "Full demo executed all 8 planned steps")
        check(len(summary["errors_found"]) == 2, "Detected 2 ERROR lines in checkout.log")
        check(summary["recovered_retries"] == 1, "Recovered from 1 flaky tool call")
        check(summary["blocked_attempts"] == 3, "Blocked all 3 escape attempts (../, /etc/passwd, symlink)")
        check(
            summary["owners"] == {"checkout": "payments-oncall", "auth": "identity-oncall"},
            "Loaded runbook owners from CSV",
        )
        check(summary["audit_count"] == 8, "Append-only JSONL audit log holds 8 events")

        events = sandbox_tools.load_audit_events(ws, log_agent.AUDIT_LOG_PATH)
        check(
            [e["step"] for e in events] == [1, 2, 3, 4, 5, 6, 7, 8],
            "JSONL audit records preserve exact step order",
        )
        check(
            events[1]["ok"] is True and events[1]["attempts"] == 2,
            "Audit event for step 2 records retry recovery (attempts=2)",
        )
        check(
            events[3]["error_type"] == "ToolError" and events[3]["ok"] is False,
            "Audit event for missing file records structured ToolError",
        )

    # 2. CLI smoke test
    cli = subprocess.run(
        [sys.executable, str(PROJECT_DIR / "log_agent.py")],
        text=True,
        capture_output=True,
        timeout=10,
    )
    check(cli.returncode == 0, "log_agent.py exits cleanly with code 0", cli.stderr)
    check("Blocked escapes   : 3" in cli.stdout, "CLI report prints blocked escape summary")
    check("Retries recovered : 1" in cli.stdout, "CLI report prints retry recovery summary")

    # 3. Verify zero temp files polluted the repo folder
    after_files = sorted(p.name for p in PROJECT_DIR.iterdir())
    # Ignore __pycache__ created by importing modules in Python
    before_clean = [f for f in before_files if f != "__pycache__"]
    after_clean = [f for f in after_files if f != "__pycache__"]
    check(after_clean == before_clean, "Zero temporary files left in project directory")

    print(f"\nResult: {'ALL PASSED' if failures == 0 else f'{failures} FAILED'}")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
