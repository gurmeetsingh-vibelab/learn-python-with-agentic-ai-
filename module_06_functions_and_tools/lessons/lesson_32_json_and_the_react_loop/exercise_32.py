# Lesson 32 Exercise: JSON & The ReAct Tool Loop
# Complete each function below using ONLY Modules 01-05, Lessons 27-32, and import json.

import json


def parse_action_json(raw_json):
    """Parse raw_json with json.loads() and return (tool, arg, done)."""
    # TODO: Decode raw_json and return (data.get("tool"), data.get("arg", ""), bool(data.get("done", False))).
    return ("__TODO__", "", False)


def serialize_observation(step, tool, result, ok=True):
    """Return a pretty JSON string (indent=2) with keys 'step', 'tool', 'result', and 'ok'."""
    # TODO: Build a dict and return json.dumps(record, indent=2).
    return ""


def run_react_step(raw_json, registry):
    """Execute one JSON tool call against registry.
    Return:
    - ('DONE', arg) if done is True
    - ('ERROR', f'Unknown tool: {tool}') if tool is missing from registry
    - ('OBSERVE', registry[tool](arg)) otherwise
    """
    # TODO: Reuse parse_action_json(raw_json) and registry.get(tool).
    return ("", "")


def run_mini_react(planned_json_calls, registry, max_steps=3):
    """Run a bounded ReAct loop and return (status, observations).
    - Stop on 'DONE' -> status = 'resolved' (do NOT append DONE to observations)
    - Append each non-DONE result string to observations
    - If max_steps runs out before 'DONE' -> status = 'limit_reached'
    """
    # TODO: Loop while step < max_steps and step < len(planned_json_calls).
    return ("", [])


# ================= CHECKS (do not edit below) =================
print("=== Lesson 32 Exercise Checks ===")

parsed = parse_action_json('{"tool": "ping", "arg": "api", "done": false}')
parsed_done = parse_action_json('{"tool": null, "arg": "All clear", "done": true}')
if parsed[0] == "__TODO__":
    print("[TODO] Task 1: parse_action_json still returns placeholder.")
elif parsed == ("ping", "api", False) and parsed_done == (None, "All clear", True):
    print("[PASS] Task 1: parse_action_json converts JSON null/true/false cleanly.")
else:
    print(f"[FAIL] Task 1: got parsed={parsed}, parsed_done={parsed_done}.")

obs_json = serialize_observation(1, "ping", "ok", ok=True)
if obs_json == "":
    print("[TODO] Task 2: serialize_observation still returns ''.")
elif "\n" in obs_json and json.loads(obs_json) == {"step": 1, "tool": "ping", "result": "ok", "ok": True}:
    print("[PASS] Task 2: serialize_observation outputs pretty indented JSON.")
else:
    print(f"[FAIL] Task 2: got {obs_json!r}.")

test_registry = {"ping": lambda target: f"pong:{target}"}
rs_obs = run_react_step('{"tool": "ping", "arg": "db", "done": false}', test_registry)
rs_err = run_react_step('{"tool": "wipe", "arg": "db", "done": false}', test_registry)
rs_done = run_react_step('{"tool": null, "arg": "Finished", "done": true}', test_registry)
if rs_obs == ("", ""):
    print("[TODO] Task 3: run_react_step still returns ('', '').")
elif rs_obs == ("OBSERVE", "pong:db") and rs_err == ("ERROR", "Unknown tool: wipe") and rs_done == ("DONE", "Finished"):
    print("[PASS] Task 3: run_react_step routes DONE, ERROR, and OBSERVE properly.")
else:
    print(f"[FAIL] Task 3: got obs={rs_obs}, err={rs_err}, done={rs_done}.")

plan = [
    '{"tool": "ping", "arg": "api", "done": false}',
    '{"tool": null, "arg": "Done!", "done": true}',
]
status1, obs1 = run_mini_react(plan, test_registry, max_steps=3)
status2, obs2 = run_mini_react([plan[0], plan[0]], test_registry, max_steps=1)
if status1 == "":
    print("[TODO] Task 4: run_mini_react still returns ('', []).")
elif status1 == "resolved" and obs1 == ["pong:api"] and status2 == "limit_reached" and obs2 == ["pong:api"]:
    print("[PASS] Task 4: run_mini_react resolves on DONE and stops at max_steps.")
else:
    print(f"[FAIL] Task 4: got ({status1}, {obs1}) and ({status2}, {obs2}).")
