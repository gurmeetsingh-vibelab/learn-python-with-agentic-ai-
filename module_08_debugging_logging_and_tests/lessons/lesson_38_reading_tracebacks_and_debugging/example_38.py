# Lesson 38 Example: Reading Tracebacks & Debugging
# Agentic AI Tie-In: Diagnosing broken tool JSON, classic Python errors, and runaway loops

import json
import traceback


# --- 1. Generating and reading a real multi-frame traceback ---
def parse_tool_payload(raw_json):
    """Parse a JSON tool call string and extract the 'path' argument."""
    data = json.loads(raw_json)
    return data["args"]["path"]


def run_tool_step(raw_json):
    """Outer caller so the traceback has more than one frame."""
    return parse_tool_payload(raw_json)


print("=== 1. Multi-Frame Traceback (Read Bottom-to-Top) ===")
bad_payload = '{"tool": "read_log", "args": {"file": "app.log"}}'
try:
    run_tool_step(bad_payload)
except KeyError:
    tb_text = traceback.format_exc()
    print(tb_text.strip())
    print("-> Bottom line tells you WHAT broke: KeyError: 'path'")
    print("-> Frame above it tells you WHERE it broke: parse_tool_payload()")
    print("-> Frame above that shows WHO called it: run_tool_step()")


# --- 2. Diagnosing the 6 runtime classic errors (Syntax/Indentation happen pre-run) ---
print("\n=== 2. Classic Runtime Errors Caught & Diagnosed ===")
error_demos = [
    ("NameError", lambda: unknown_variable),  # noqa: F821
    ("TypeError", lambda: "step " + 1),
    ("ValueError", lambda: int("five")),
    ("KeyError", lambda: {"tool": "search"}["args"]),
    ("IndexError", lambda: ["step1", "step2"][5]),
    ("AttributeError", lambda: None.strip()),
]

for label, broken_fn in error_demos:
    try:
        broken_fn()
    except Exception as exc:
        print(f"  {label:<14} | {type(exc).__name__}: {exc}")


# --- 3. Debugging checklist: repr(), assert, and binary search ---
print("\n=== 3. Systematic Debugging Toolkit ===")

# 3a. repr() exposes hidden characters (like trailing newline or smart quotes)
raw_arg = "  app.log\n"
print(f"Plain print : {raw_arg}")
print(f"repr() view : {raw_arg!r}")

# 3b. assert catches impossible assumptions immediately
max_steps = 4
assert max_steps > 0, f"max_steps must be positive, got {max_steps}"
print(f"assert ok   : max_steps={max_steps}")

# 3c. Binary search over an ordered list of agent step outcomes
steps = [
    {"step": 1, "ok": True},
    {"step": 2, "ok": True},
    {"step": 3, "ok": True},
    {"step": 4, "ok": True},
    {"step": 5, "ok": False},
    {"step": 6, "ok": False},
    {"step": 7, "ok": False},
    {"step": 8, "ok": False},
]

low = 0
high = len(steps) - 1
first_bad = None
while low <= high:
    mid = (low + high) // 2
    print(f"  binary search checking index {mid} (step {steps[mid]['step']}, ok={steps[mid]['ok']})")
    if steps[mid]["ok"]:
        low = mid + 1
    else:
        first_bad = steps[mid]["step"]
        high = mid - 1
print(f"First failing step found: step {first_bad}")


# --- 4. Agentic AI tie-in: Detecting a runaway loop ---
print("\n=== 4. Detecting a Runaway Agent Loop ===")
action_history = ["read_log", "search_docs", "search_docs", "search_docs"]
for index in range(1, len(action_history)):
    previous = action_history[index - 1]
    current = action_history[index]
    if current == previous:
        print(f"ALERT: Runaway repeat at step {index + 1} -> {current!r} repeated twice in a row!")
        break
