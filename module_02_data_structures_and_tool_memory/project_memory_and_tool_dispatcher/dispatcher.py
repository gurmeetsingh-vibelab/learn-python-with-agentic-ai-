"""Module 02 Project: Tool-Dispatching Agent with Working Memory & Token Budgeter."""

import json
from typing import Callable


def estimate_tokens(text: str) -> int:
    """Estimate token count for a text block."""
    return max(1, len(text) // 4) if text.strip() else 0


def build_tool_registry() -> dict[str, Callable[[dict[str, object]], str]]:
    """Return the built-in tool registry."""

    def search_runbook(args: dict[str, object]) -> str:
        topic = str(args.get("topic", "")).strip()
        return f"Runbook guidance for '{topic}': check connection pool & retry backoff."

    def query_metrics(args: dict[str, object]) -> str:
        service = str(args.get("service", "api"))
        return f"Metrics[{service}]: p99=420ms, error_rate=4.2%"

    def restart_service(args: dict[str, object]) -> str:
        service = str(args.get("service", "api"))
        return f"Action executed: restarted '{service}'."

    return {
        "search_runbook": search_runbook,
        "query_metrics": query_metrics,
        "restart_service": restart_service,
    }


def trim_messages_to_budget(
    messages: list[dict[str, str]],
    max_tokens: int,
) -> list[dict[str, str]]:
    """Keep index 0 (system message) pinned and include as many most-recent messages as fit."""
    if not messages:
        return []

    system_msg = messages[0]
    system_cost = estimate_tokens(system_msg["content"])
    if system_cost > max_tokens:
        return [system_msg]

    remaining_budget = max_tokens - system_cost
    selected_recent: list[dict[str, str]] = []

    for msg in reversed(messages[1:]):
        msg_cost = estimate_tokens(msg["content"])
        if msg_cost <= remaining_budget:
            selected_recent.append(msg)
            remaining_budget -= msg_cost
        else:
            break

    selected_recent.reverse()
    return [system_msg] + selected_recent


def execute_json_tool_call(
    raw_json_call: str,
    registry: dict[str, Callable[[dict[str, object]], str]],
    allowed_tools: set[str],
    seen_calls: set[str],
    audit_log: list[tuple[int, str, str]],
) -> dict[str, str]:
    """Parse, authorize, deduplicate, and execute a JSON tool call."""
    step = len(audit_log) + 1
    try:
        payload = json.loads(raw_json_call)
    except json.JSONDecodeError as exc:
        audit_log.append((step, "<invalid_json>", "error_json"))
        return {"role": "tool", "content": f"ERROR: Malformed JSON tool call ({exc.msg})"}

    if not isinstance(payload, dict) or "tool" not in payload:
        audit_log.append((step, "<missing_tool>", "error_schema"))
        return {"role": "tool", "content": "ERROR: JSON payload must contain 'tool' key"}

    tool_name = str(payload["tool"])
    args = payload.get("args", {})
    if not isinstance(args, dict):
        audit_log.append((step, tool_name, "error_args"))
        return {"role": "tool", "content": "ERROR: 'args' must be a JSON object"}

    if tool_name not in registry:
        audit_log.append((step, tool_name, "error_unknown_tool"))
        return {"role": "tool", "content": f"ERROR: Unknown tool '{tool_name}'"}

    if tool_name not in allowed_tools:
        audit_log.append((step, tool_name, "denied_rbac"))
        return {"role": "tool", "content": f"DENIED: Tool '{tool_name}' not permitted for role"}

    canonical_key = json.dumps({"tool": tool_name, "args": args}, sort_keys=True)
    if canonical_key in seen_calls:
        audit_log.append((step, tool_name, "skipped_duplicate"))
        return {"role": "tool", "content": f"SKIPPED: Duplicate call to '{tool_name}'"}

    seen_calls.add(canonical_key)
    output = registry[tool_name](args)
    audit_log.append((step, tool_name, "ok"))
    return {"role": "tool", "content": output}


def main() -> None:
    registry = build_tool_registry()
    analyst_allowed = {"search_runbook", "query_metrics"}
    seen_calls: set[str] = set()
    audit_log: list[tuple[int, str, str]] = []

    messages: list[dict[str, str]] = [
        {"role": "system", "content": "You are an Incident Analyst Agent."},
        {"role": "user", "content": "Investigate checkout latency."},
    ]

    simulated_model_calls = [
        '{"tool": "query_metrics", "args": {"service": "checkout-api"}}',
        '{"tool": "query_metrics", "args": {"service": "checkout-api"}}',
        '{"tool": "restart_service", "args": {"service": "checkout-api"}}',
        '{"tool": "search_runbook", "args": {"topic": "latency"}}',
        "{bad json",
    ]

    for raw_call in simulated_model_calls:
        tool_msg = execute_json_tool_call(raw_call, registry, analyst_allowed, seen_calls, audit_log)
        messages.append(tool_msg)

    budgeted_context = trim_messages_to_budget(messages, max_tokens=55)

    print("=== AUDIT TRAIL (IMMUTABLE TUPLES) ===")
    for entry in audit_log:
        print(" ", entry)

    print(f"\n=== BUDGETED CONTEXT ({len(budgeted_context)}/{len(messages)} messages kept) ===")
    for msg in budgeted_context:
        print(f"  [{msg['role']}] {msg['content']}")


if __name__ == "__main__":
    main()
