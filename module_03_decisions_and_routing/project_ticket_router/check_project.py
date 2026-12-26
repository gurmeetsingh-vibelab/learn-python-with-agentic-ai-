# Automated verification script for project_ticket_router/ticket_router.py
# (This check harness uses standard library subprocess to test multiple ticket scenarios.)

import subprocess
import sys
from pathlib import Path

APP_PATH = Path(__file__).parent / "ticket_router.py"

SCENARIOS = [
    (
        "Blank whitespace ticket asks for clarification",
        "   \nfree\n0\n0.95\n\nno\n",
        ["DECISION : ask_clarification", "blank"],
    ),
    (
        "Enterprise HTTP 503 outage escalates immediately",
        "URGENT: Checkout returning 503\nEnterprise\n0\n0.92\n\nno\n",
        ["INTENT   : outage (on-call-sre)", "PRIORITY : high", "DECISION : escalate"],
    ),
    (
        "High-value refund without approval escalates",
        "Please refund duplicate invoice\npro\n250\n0.90\n\nno\n",
        ["INTENT   : billing (billing-team)", "RISK: high", "APPROVAL : pending", "DECISION : escalate"],
    ),
    (
        "High-value refund WITH approval executes",
        "Please refund duplicate invoice\npro\n250\n0.90\n\nyes\n",
        ["INTENT   : billing (billing-team)", "APPROVAL : approved", "DECISION : execute"],
    ),
    (
        "Upstream last_error escalates even when approved",
        "Small invoice question\npro\n0\n0.95\nStripe 503 timeout\nyes\n",
        ["ERROR: Stripe 503 timeout", "DECISION : escalate"],
    ),
    (
        "Security delete request without approval escalates",
        "Please DELETE all workspace logs\nfree\n0\n0.99\n\nno\n",
        ["INTENT   : security (security-ops)", "RISK: high", "DECISION : escalate"],
    ),
    (
        "Low confidence general ticket asks for clarification",
        "Something feels weird today\nfree\n0\n0.55\n\nno\n",
        ["INTENT   : general (general-inbox)", "DECISION : ask_clarification"],
    ),
    (
        "Normal confident free-tier question executes",
        "How do I update my profile picture?\nfree\n0\n0.91\n\nno\n",
        ["INTENT   : general (general-inbox)", "PRIORITY : normal", "RISK: low", "DECISION : execute"],
    ),
]

passed = 0
failed = 0

for name, stdin_data, expected_fragments in SCENARIOS:
    result = subprocess.run(
        [sys.executable, str(APP_PATH)],
        input=stdin_data,
        text=True,
        capture_output=True,
        check=False,
    )
    missing = [frag for frag in expected_fragments if frag not in result.stdout]
    if result.returncode == 0 and not missing:
        print(f"[PASS] {name}")
        passed += 1
    else:
        print(f"[FAIL] {name}")
        if result.returncode != 0:
            print(f"       exit={result.returncode} stderr={result.stderr.strip()}")
        if missing:
            print(f"       missing={missing}")
        failed += 1

print(f"\nSummary: {passed} passed, {failed} failed")
sys.exit(0 if failed == 0 else 1)
