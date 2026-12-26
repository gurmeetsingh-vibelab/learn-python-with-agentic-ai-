# Automated Check Script for Mini-Project 02: Prompt Template Builder
# NOTE: This test runner uses subprocess, def, and if (taught in later modules).
#       prompt_builder.py itself uses ONLY Modules 01–02 concepts!

import subprocess
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
SCRIPT = PROJECT_DIR / "prompt_builder.py"

sample_input = (
    "  billing triage bot  \n"
    "  Alice.PATEL@Example.COM  \n"
    "  Error 503 during checkout!!  Please check this error ASAP so customers can pay.  \n"
    "45\n"
)

result = subprocess.run(
    [sys.executable, str(SCRIPT)],
    input=sample_input,
    text=True,
    capture_output=True,
    check=False,
)

if result.returncode != 0:
    print("[FAIL] prompt_builder.py exited with error:")
    print(result.stderr)
    sys.exit(1)

output = result.stdout
print(output)

checks = [
    ("Banner printed", "=" * 52 in output),
    ("Agent name cleaned to Title Case", "You are Billing Triage Bot running on agent-mini-1." in output),
    ("Raw email shown with repr()", "'  Alice.PATEL@Example.COM  '" in output),
    ("Customer email cleaned & lowercased", "Clean email    : alice.patel@example.com" in output),
    ("JSON braces rendered literally", '{"sender": "alice.patel@example.com", "category": "support", "reply": "..."}' in output),
    ("Message truncated to 45 chars", "USER: Error 503 during checkout. Please check this " in output),
    ("Case-insensitive 'error' count is 2", "'error' count  : 2" in output),
    ("Estimated cost formatted to 6 decimals", "Est. cost USD  | $" in output),
]

passed = 0
print("\n--- PROJECT CHECK RESULTS ---")
for label, ok in checks:
    if ok:
        print(f"[PASS] {label}")
        passed += 1
    else:
        print(f"[FAIL] {label}")

print(f"\nPassed {passed}/{len(checks)} checks.")
if passed != len(checks):
    sys.exit(1)
