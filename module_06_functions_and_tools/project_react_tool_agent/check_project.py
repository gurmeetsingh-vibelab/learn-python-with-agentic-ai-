"""Automated checks for project_react_tool_agent/react_agent.py."""

import importlib.util
import json
import pathlib
import subprocess
import sys

SCRIPT = pathlib.Path(__file__).resolve().parent / "react_agent.py"
source = SCRIPT.read_text(encoding="utf-8")
line_count = len(source.splitlines())
failures = 0


def check(condition, label, detail=""):
    global failures
    if condition:
        print(f"[PASS] {label}")
    else:
        failures += 1
        msg = f" ({detail})" if detail else ""
        print(f"[FAIL] {label}{msg}")


print("=== Checking react_agent.py ===")

# 1. Zero-forward-reference static checks (Modules 01-06 only)
for forbidden in ("class ", "try:", "except ", "pathlib", "yield ", "async ", "await ", "__main__", "@"):
    check(forbidden not in source, f"No forbidden construct {forbidden.strip()!r}")

imports = [line.strip() for line in source.splitlines() if line.strip().startswith(("import ", "from "))]
check(imports == ["import json"], f"Only allowed import is 'import json' (got {imports})")
check(110 <= line_count <= 140, f"Line count within 110-140 lines (got {line_count})")

# 2. Subprocess run check
result = subprocess.run(
    [sys.executable, str(SCRIPT)],
    text=True,
    capture_output=True,
    timeout=10,
)
out = result.stdout
check(result.returncode == 0, "Exits cleanly with code 0", result.stderr)
check("Registered tools: check_health, lookup_billing, search_runbook" in out, "Prints registered tools")
check("RB-204" in out, "Resolves 503 checkout ticket with RB-204")
check("RB-112" in out, "Resolves billing refund ticket with RB-112")
check("'blocked'" in out and "delete_db" in out, "Blocks disallowed delete_db tool via RBAC")
check("=== Serialized Session Report (JSON) ===" in out, "Outputs serialized JSON session report")

json_tail = out.split("=== Serialized Session Report (JSON) ===")[-1].strip()
parsed_report = json.loads(json_tail)
check(parsed_report["status"] == "resolved" and parsed_report["steps"] == 3, "Serialized JSON report is valid and resolved in 3 steps")

# 3. Direct function checks (silence top-level demo print output)
import contextlib
import io

spec = importlib.util.spec_from_file_location("react_agent", SCRIPT)
mod = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(mod)

# Sliding window + token budgeter
long_history = [{"role": "tool", "content": "x" * 160} for _ in range(5)]
win = mod.build_context_window("sys prompt", long_history, max_recent=4, max_tokens=50)
check(win[0]["role"] == "system" and len(win) == 2, f"Token budgeter pins system prompt and prunes old entries (len={len(win)})")

# Tool dispatch RBAC & unknown tool
check(mod.dispatch_tool(mod.TOOL_REGISTRY, {"check_health"}, "check_health", "checkout")[0] == "ok", "dispatch_tool runs permitted registered tool")
check(mod.dispatch_tool(mod.TOOL_REGISTRY, {"check_health"}, "lookup_billing", "acct-101")[0] == "blocked", "dispatch_tool blocks tool outside allowed_tools")
check(mod.dispatch_tool(mod.TOOL_REGISTRY, {"ghost"}, "ghost", "x")[0] == "error", "dispatch_tool returns error for unregistered tool")

# Hard max_steps guard
limited = mod.run_agent_session("503 outage", mod.TOOL_REGISTRY, max_steps=1)
check(limited["status"] == "limit_reached" and limited["steps"] == 1, "run_agent_session respects max_steps=1 ceiling")

print(f"\nResult: {'ALL PASSED' if failures == 0 else f'{failures} FAILED'}")
sys.exit(1 if failures else 0)
