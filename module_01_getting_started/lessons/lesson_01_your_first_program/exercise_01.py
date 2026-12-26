# Lesson 01 Exercise: Your First Agent Startup Banner
# Goal: Practice print(), comments (#), and top-to-bottom execution.
# Replace each "# TODO:" instruction below with a working print() statement.
#
# Run this file with:
#   python3 module_01_getting_started/lessons/lesson_01_your_first_program/exercise_01.py

# Step 1: Replace "TODO" with 30 equals signs:
#   ==============================
# TODO: Edit the text inside the quotes below.
top_border = "TODO"
print(top_border)

# Step 2: Replace "TODO" with the exact title line:
#   MY FIRST AGENT IS ONLINE
# TODO: Edit the text inside the quotes below.
title_line = "TODO"
print(title_line)

# Step 3: Replace "TODO" with the exact startup log line:
#   [BOOT] Waiting for first task...
# TODO: Edit the text inside the quotes below.
boot_line = "TODO"
print(boot_line)

# Step 4: Replace "TODO" with 30 equals signs again:
#   ==============================
# TODO: Edit the text inside the quotes below.
bottom_border = "TODO"
print(bottom_border)

# (Notice how we store each line before printing it — you will learn
#  everything about variables like top_border in Lesson 02!)

# === AUTO-CHECK (Uses concepts from later modules — do not worry about this code yet!) ===
print()
print("--- Exercise Self-Check ---")
checks = [
    ("Step 1 (top border)", top_border, "=============================="),
    ("Step 2 (title line)", title_line, "MY FIRST AGENT IS ONLINE"),
    ("Step 3 (boot log)", boot_line, "[BOOT] Waiting for first task..."),
    ("Step 4 (bottom border)", bottom_border, "=============================="),
]
for label, actual, expected in checks:
    if actual == "TODO":
        print("[TODO]", label, "- replace 'TODO' and print the line.")
    elif actual == expected:
        print("[PASS]", label)
    else:
        print("[FAIL]", label, "| Expected:", expected, "| Got:", actual)
