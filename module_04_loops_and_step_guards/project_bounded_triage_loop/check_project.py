"""Automated checks for project_bounded_triage_loop/bounded_triage.py."""

import pathlib
import subprocess
import sys

SCRIPT = pathlib.Path(__file__).resolve().parent / "bounded_triage.py"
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


print("=== Checking bounded_triage.py ===")

# 1. Zero-forward-reference static checks (Modules 01-04 only)
for forbidden in ("def ", "try:", "except", "import ", "__main__", "class ", "lambda "):
    check(forbidden not in source, f"No forbidden keyword {forbidden.strip()!r}")

check(55 <= line_count <= 75, f"Line count within 55-75 lines (got {line_count})")

# 2. Functional test with blank ticket, invalid max_steps, resolved & escalated tickets, quit
sample_stdin = "\n".join([
    "",                    # blank ticket -> rejected
    "   ",                 # whitespace ticket -> rejected
    "503 checkout outage", # critical (needs 3 steps)
    "abc",                 # invalid non-numeric -> rejected
    "0",                   # out of range -> rejected
    "9",                   # out of range -> rejected
    "2",                   # max_steps=2 -> ESCALATED!
    "Invoice refund #12",  # billing (needs 2 steps)
    "2",                   # max_steps=2 -> RESOLVED on step 2/2
    "503 API down again",  # critical (needs 3 steps)
    "4",                   # max_steps=4 -> RESOLVED on step 3/4
    "q",                   # exit cleanly
]) + "\n"

result = subprocess.run(
    [sys.executable, str(SCRIPT)],
    input=sample_stdin,
    text=True,
    capture_output=True,
    timeout=10,
)
out = result.stdout

check(result.returncode == 0, "Exits cleanly with code 0 on 'q'", result.stderr)
check(out.count("Blank ticket rejected") == 2, "Rejects both blank/whitespace tickets")
check(out.count("whole number from 1 to 5") == 3, "Rejects 'abc', '0', and '9' safely via .isdigit()")
check("[ESCALATED] Ticket #1 (critical) hit max_steps=2." in out, "Escalates critical ticket when max_steps=2")
check("[RESOLVED] Ticket #2 (billing) solved on step 2/2." in out, "Resolves billing ticket on step 2/2")
check("[RESOLVED] Ticket #3 (critical) solved on step 3/4." in out, "Resolves critical ticket on step 3/4")
check("Total tickets : 3" in out, "Summary reports Total tickets : 3")
check("Resolved      : 2" in out, "Summary reports Resolved      : 2")
check("Escalated     : 1" in out, "Summary reports Escalated     : 1")
check("Total steps   : 7" in out, "Summary reports Total steps   : 7 (2+2+3)")
check("=== Session Trace Report ===" in out and "-> ESCALATED:" in out, "Trace report records escalation")

# 3. Empty session test with uppercase QUIT
quit_result = subprocess.run(
    [sys.executable, str(SCRIPT)],
    input="QUIT\n",
    text=True,
    capture_output=True,
    timeout=10,
)
check(
    quit_result.returncode == 0 and "No tickets processed." in quit_result.stdout,
    "Immediate 'QUIT' exits cleanly with empty summary",
)

print(f"\nResult: {'ALL PASSED' if failures == 0 else f'{failures} FAILED'}")
sys.exit(1 if failures else 0)
