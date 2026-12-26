# Automated checker for Module 01 Mini-Project: Agent Startup & Token Cost Calculator
# Note: This checker script uses concepts from later modules (imports, functions, lists).
# Do not worry about reading this file yet — just run it to verify cost_calculator.py!

import pathlib
import subprocess
import sys

SCRIPT_PATH = pathlib.Path(__file__).resolve().parent / "cost_calculator.py"

TEST_CASES = [
    {
        "name": "Standard triage run (1200 prompt, 400 reply, 100 runs)",
        "stdin": "TriageBot\n1200\n400\n100\n",
        "expected": [
            "Agent: TriageBot",
            "Model: mini-agent-1",
            "Input tokens: 300 | non-empty?: True",
            "Output tokens: 100",
            "Total tokens per run: 400",
            "Cost per run (USD): 0.00175",
            "Daily runs: 100",
            "Projected daily cost (USD): 0.175",
            "Status: ONLINE",
        ],
    },
    {
        "name": "Zero prompt chars check (bool edge case)",
        "stdin": "EmptyBot\n0\n20\n10\n",
        "expected": [
            "Agent: EmptyBot",
            "Input tokens: 0 | non-empty?: False",
            "Output tokens: 5",
            "Total tokens per run: 5",
            "Cost per run (USD): 5e-05",
            "Daily runs: 10",
            "Projected daily cost (USD): 0.0005",
        ],
    },
]

failures = 0
print("=== Checking project_agent_cost_calculator/cost_calculator.py ===")
for case in TEST_CASES:
    result = subprocess.run(
        [sys.executable, str(SCRIPT_PATH)],
        input=case["stdin"],
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        print("[FAIL]", case["name"], "- exited with code", result.returncode)
        print(result.stderr.strip())
        failures += 1
        continue

    missing = [line for line in case["expected"] if line not in result.stdout]
    if missing:
        print("[FAIL]", case["name"], "- missing lines:", missing)
        failures += 1
    else:
        print("[PASS]", case["name"])

print()
if failures == 0:
    print("ALL CHECKS PASSED!")
else:
    print(failures, "CHECK(S) FAILED.")
    sys.exit(1)
