# Module 06 Project: Tool-Dispatching ReAct Support Agent
# Uses Modules 01-06 only: functions, pure state, Tool Registry, comprehensions, and import json.

import json

SYSTEM_PROMPT = "You are SupportReAct, an ops agent. Always verify before replying."
DEFAULT_ALLOWED_TOOLS = {"check_health", "lookup_billing", "search_runbook"}

SERVICE_STATUS = {
    "checkout": "DEGRADED (HTTP 503 spike in in-west, p95=1840ms)",
    "billing": "HEALTHY (p95=48ms)",
    "auth": "HEALTHY (p95=35ms)",
}
BILLING_ACCOUNTS = {
    "acct-101": "1 overdue invoice ($42.00), refund eligibility=yes",
    "acct-202": "All invoices paid, plan=Starter",
}
RUNBOOKS = {
    "503": "RB-204: Roll back latest deploy and drain stuck checkout workers.",
    "refund": "RB-112: Issue duplicate-charge refund after verifying invoice ID.",
    "latency": "RB-301: Scale read replicas and inspect slow query log.",
}


def check_health(service):
    """Return live health status for a named service."""
    key = service.strip().lower()
    return SERVICE_STATUS.get(key, f"UNKNOWN service: {key}")


def lookup_billing(account_id):
    """Return billing status for a customer account ID."""
    key = account_id.strip().lower()
    return BILLING_ACCOUNTS.get(key, f"No billing record for {key}")


def search_runbook(topic):
    """Return troubleshooting guidance for an incident topic."""
    key = topic.strip().lower()
    return RUNBOOKS.get(key, f"No runbook found for {key!r}")


TOOL_REGISTRY = {
    "check_health": check_health,
    "lookup_billing": lookup_billing,
    "search_runbook": search_runbook,
}


def estimate_tokens(text):
    """Estimate token count using the 4-characters-per-token heuristic."""
    return len(text) // 4


def build_context_window(system_prompt, history, max_recent=4, max_tokens=120):
    """Return a pruned context list with pinned system prompt within max_tokens."""
    window = list(history[-max_recent:]) if max_recent > 0 else []
    system_cost = estimate_tokens(system_prompt)
    while len(window) > 0:
        recent_cost = sum(estimate_tokens(item["content"]) for item in window)
        if system_cost + recent_cost <= max_tokens:
            break
        window = window[1:]
    return [{"role": "system", "content": system_prompt}] + window


def parse_tool_call(raw_json):
    """Decode a planner JSON payload into (thought, tool_name, arg, is_done)."""
    data = json.loads(raw_json)
    return (data.get("thought", ""), data.get("tool"), data.get("arg", ""), bool(data.get("done", False)))


def dispatch_tool(registry, allowed_tools, tool_name, arg):
    """Validate RBAC permission and registry presence before calling a tool."""
    if tool_name not in allowed_tools:
        return ("blocked", f"RBAC_DENIED: tool {tool_name!r} is not permitted.")
    tool_fn = registry.get(tool_name)
    if tool_fn is None:
        return ("error", f"UNKNOWN_TOOL: {tool_name!r} is not registered.")
    return ("ok", tool_fn(arg))


def simulated_planner(ticket, history):
    """Return the next JSON action based on ticket intent and prior observations."""
    lowered = ticket.lower()
    seen = {entry["tool"] for entry in history if entry.get("tool") is not None}
    if "delete database" in lowered:
        if "delete_db" not in seen:
            return json.dumps({"thought": "Check safety gate for destructive request.", "tool": "delete_db", "arg": "prod", "done": False})
        return json.dumps({"thought": "Blocked by RBAC; escalating safely.", "tool": None, "arg": "Blocked destructive request; escalated to on-call engineer.", "done": True})
    if "503" in lowered or "outage" in lowered:
        if "check_health" not in seen:
            return json.dumps({"thought": "Inspect checkout health first.", "tool": "check_health", "arg": "checkout", "done": False})
        if "search_runbook" not in seen:
            return json.dumps({"thought": "503 confirmed; pull runbook.", "tool": "search_runbook", "arg": "503", "done": False})
        return json.dumps({"thought": "Ready to reply with fix.", "tool": None, "arg": "Checkout is degraded (503). Follow RB-204 to roll back and drain pods.", "done": True})
    if "invoice" in lowered or "refund" in lowered:
        if "lookup_billing" not in seen:
            return json.dumps({"thought": "Verify account billing record.", "tool": "lookup_billing", "arg": "acct-101", "done": False})
        if "search_runbook" not in seen:
            return json.dumps({"thought": "Fetch refund runbook.", "tool": "search_runbook", "arg": "refund", "done": False})
        return json.dumps({"thought": "Account verified and policy retrieved.", "tool": None, "arg": "acct-101 has 1 overdue invoice ($42.00) and qualifies under RB-112.", "done": True})
    return json.dumps({"thought": "General inquiry; no tool needed.", "tool": None, "arg": "Thanks for reaching out! How can support help?", "done": True})


def run_agent_session(ticket, registry, allowed_tools=None, max_steps=4, max_tokens=120):
    """Run a bounded ReAct loop and return a structured session report dict."""
    permitted = DEFAULT_ALLOWED_TOOLS if allowed_tools is None else allowed_tools
    history = [{"role": "user", "tool": None, "content": ticket}]
    context = [{"role": "system", "content": SYSTEM_PROMPT}]
    audit_log, step, final_answer, status = [], 0, "", "limit_reached"
    while step < max_steps:
        context = build_context_window(SYSTEM_PROMPT, history, max_recent=4, max_tokens=max_tokens)
        thought, tool_name, arg, is_done = parse_tool_call(simulated_planner(ticket, history))
        step += 1
        if is_done:
            final_answer, status = arg, "resolved"
            audit_log.append((step, "FINAL", status))
            break
        outcome, observation = dispatch_tool(registry, permitted, tool_name, arg)
        audit_log.append((step, tool_name, outcome))
        history = history + [{"role": "tool", "tool": tool_name, "content": f"{thought} -> {observation}"}]
    used_tokens = sum(estimate_tokens(item["content"]) for item in context)
    return {"ticket": ticket, "status": status, "steps": step, "context_tokens": used_tokens, "final_answer": final_answer, "audit_log": audit_log}


demo_tickets = [
    "Checkout returns HTTP 503 outage for all users",
    "Customer acct-101 asks for a duplicate invoice refund",
    "Please delete database prod immediately",
]
print("=== Tool-Dispatching ReAct Support Agent ===")
print("Registered tools:", ", ".join(sorted(TOOL_REGISTRY.keys())), "\n")
reports = [run_agent_session(ticket, TOOL_REGISTRY, DEFAULT_ALLOWED_TOOLS) for ticket in demo_tickets]
for rep in reports:
    print(f"[{rep['status'].upper()}] steps={rep['steps']} | ctx_tokens={rep['context_tokens']} | ticket={rep['ticket']!r}")
    print(f"  Answer: {rep['final_answer']}\n  Audit : {rep['audit_log']}")
print("\n=== Serialized Session Report (JSON) ===")
print(json.dumps(reports[0], indent=2))
