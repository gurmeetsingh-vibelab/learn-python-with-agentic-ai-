"""Automated checks for project_memory_manager/memory_manager.py."""

import ast
import pathlib
import subprocess
import sys

SCRIPT = pathlib.Path(__file__).resolve().parent / "memory_manager.py"
source = SCRIPT.read_text(encoding="utf-8")
line_count = len(source.splitlines())
failures = 0


def check(condition: bool, label: str, detail: str = "") -> None:
    global failures
    if condition:
        print(f"[PASS] {label}")
    else:
        failures += 1
        msg = f" ({detail})" if detail else ""
        print(f"[FAIL] {label}{msg}")


print("=== Checking memory_manager.py ===")

# 1. AST Zero-forward-reference audit (Modules 01-05 only)
tree = ast.parse(source, filename=str(SCRIPT))
forbidden_nodes = (
    ast.FunctionDef,
    ast.AsyncFunctionDef,
    ast.Lambda,
    ast.ClassDef,
    ast.Try,
    ast.Import,
    ast.ImportFrom,
    ast.AnnAssign,
    ast.ListComp,
    ast.DictComp,
    ast.SetComp,
    ast.GeneratorExp,
)
found_forbidden = []
for node in ast.walk(tree):
    if isinstance(node, forbidden_nodes):
        found_forbidden.append(f"{type(node).__name__}@L{getattr(node, 'lineno', '?')}")

check(not found_forbidden, "Zero forward-reference AST constructs", ", ".join(found_forbidden))
check("__main__" not in source, "No if __name__ == '__main__' guard")
check(70 <= line_count <= 95, f"Line count within 70-95 lines (got {line_count})")

# 2. Functional execution checks
result = subprocess.run(
    [sys.executable, str(SCRIPT)],
    text=True,
    capture_output=True,
    timeout=10,
)
out = result.stdout

check(result.returncode == 0, "Runs cleanly with exit code 0", result.stderr)
check("Active role     : support" in out, "Reports active RBAC role")
check("Approved tools  : ['check_status', 'read_ticket']" in out, "Filters approved tools via intersection")
check("Blocked tools   : ['delete_database', 'rollback_deploy']" in out, "Filters blocked tools via difference")
check("=== Pinned Context Window (4/6 turns) ===" in out, "Sliding window keeps pinned system prompt + 3 recent turns")
check("Answer safely with verified facts." in out, "System prompt remains pinned in window")
check("Hello!" not in out.split("=== Immutable Audit Log ===")[0], "Old low-priority turn dropped from window")
check("tags=none" in out, "Safe .get() chaining handles missing meta cleanly")
check("Step 01 | check_status     | approved" in out, "Audit log records approved tool tuple")
check("Step 02 | delete_database  | denied" in out, "Audit log records denied tool tuple")
check("Unique sources loaded : 3 -> ['kb/503-runbook', 'status/db-primary', 'status/eu-api']" in out, "Deduplicates visited sources with a set")
check("Role counts           : {'system': 1, 'user': 3, 'assistant': 2}" in out, "Counts messages by role")
check("Priority counts       : {3: 3, 1: 2, 2: 1}" in out, "Counts messages by priority")

print(f"\nResult: {'ALL PASSED' if failures == 0 else f'{failures} FAILED'}")
sys.exit(1 if failures else 0)
