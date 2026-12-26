# Lesson 32 Example: JSON & The ReAct (Think-Act-Observe) Tool Loop
# First standard-library import in the curriculum: import json!

import json


# 1. JSON <-> Python types (true/false/null <-> True/False/None)
sample_json = '{"service": "checkout", "healthy": false, "retries": 2, "error": null}'
parsed = json.loads(sample_json)
print("=== json.loads() ===")
print("Python dict:", parsed)
print("healthy type:", type(parsed["healthy"]).__name__, "| error is None:", parsed["error"] is None)
print()

print("=== json.dumps(indent=2) ===")
print(json.dumps(parsed, indent=2))
print()


# 2. Agent tools + dynamic Tool Registry
def check_health(target):
    """Return health telemetry for a service."""
    if target == "checkout":
        return "DEGRADED (503 timeout)"
    return f"{target}: HEALTHY"


def lookup_runbook(topic):
    """Return the matching troubleshooting runbook."""
    if topic == "503":
        return "RB-204: Roll back bad deploy and drain stuck pods."
    return f"No runbook found for {topic!r}."


TOOL_REGISTRY = {
    "check_health": check_health,
    "lookup_runbook": lookup_runbook,
}


def parse_tool_call(raw_json):
    """Decode a JSON tool-call string into (thought, tool, arg, done)."""
    payload = json.loads(raw_json)
    return (
        payload.get("thought", ""),
        payload.get("tool"),
        payload.get("arg", ""),
        bool(payload.get("done", False)),
    )


# 3. Simulated planner output: a sequence of JSON decisions
planned_responses = [
    '{"thought": "Check checkout status first.", "tool": "check_health", "arg": "checkout", "done": false}',
    '{"thought": "503 found; fetch runbook.", "tool": "lookup_runbook", "arg": "503", "done": false}',
    '{"thought": "Ready to advise operator.", "tool": null, "arg": "Apply RB-204 rollback.", "done": true}',
]

# 4. Bounded ReAct Loop (Think -> Act -> Observe)
print("=== ReAct Loop Trace ===")
max_steps = 4
observations = []
step = 0

while step < max_steps and step < len(planned_responses):
    thought, tool_name, arg, is_done = parse_tool_call(planned_responses[step])
    step += 1
    print(f"Step {step} THINK  : {thought}")

    if is_done:
        print(f"Step {step} FINAL  : {arg}")
        break

    tool_fn = TOOL_REGISTRY.get(tool_name)
    if tool_fn is None:
        obs = f"ERROR: unknown tool {tool_name!r}"
    else:
        print(f"Step {step} ACT    : {tool_name}({arg!r})")
        obs = tool_fn(arg)

    print(f"Step {step} OBSERVE: {obs}")
    observations.append({"step": step, "tool": tool_name, "observation": obs})

print()
print("=== Serialized Trace JSON ===")
print(json.dumps(observations, indent=2))
