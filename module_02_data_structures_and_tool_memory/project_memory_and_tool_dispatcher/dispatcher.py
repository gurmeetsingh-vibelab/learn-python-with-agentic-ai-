"""Module 02 Project: Tool-Dispatching Agent with Working Memory & Token Budgeter.

WHAT WE ARE BUILDING:
A complete agent runtime dispatcher that combines every data structure from Module 02:
- `dict` registry mapping tool names to first-class Python functions (`Callable`).
- `set` RBAC permissions (`allowed_tools`) and canonical call deduplication (`seen_calls`).
- `json` parsing with `try / except json.JSONDecodeError` and schema validation.
- `list` sliding/budgeted working memory keeping `messages[0]` (system prompt) pinned.
- `tuple` immutable audit records `(step, tool_name, status)` appended to `audit_log`.

Run this file:
    python module_02_data_structures_and_tool_memory/project_memory_and_tool_dispatcher/dispatcher.py
"""

import json
from typing import Callable


def estimate_tokens(text: str) -> int:
    """Estimate token count for a text block (~4 characters per token, minimum 1 if non-empty)."""
    return max(1, len(text) // 4) if text.strip() else 0


def build_tool_registry() -> dict[str, Callable[[dict[str, object]], str]]:
    """Return the built-in tool registry mapping tool names -> handler functions.

    Notice how each inner function accepts `args: dict[str, object]` and returns a `str`
    observation, and we store the function objects WITHOUT `()` so they run only when dispatched.
    """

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

    # Always pin the system prompt first so agent rules are never dropped.
    system_msg = messages[0]
    system_cost = estimate_tokens(system_msg["content"])
    if system_cost > max_tokens:
        return [system_msg]

    remaining_budget = max_tokens - system_cost
    selected_recent: list[dict[str, str]] = []

    # Walk backward from newest -> oldest (`reversed(messages[1:])`) to prioritize recent turns.
    for msg in reversed(messages[1:]):
        msg_cost = estimate_tokens(msg["content"])
        if msg_cost <= remaining_budget:
            selected_recent.append(msg)
            remaining_budget -= msg_cost
        else:
            # Stop at the first message that overflows so we keep a contiguous recent tail.
            break

    # Restore chronological order before concatenating `[system_msg] + selected_recent`.
    selected_recent.reverse()
    return [system_msg] + selected_recent


def execute_json_tool_call(
    raw_json_call: str,
    registry: dict[str, Callable[[dict[str, object]], str]],
    allowed_tools: set[str],
    seen_calls: set[str],
    audit_log: list[tuple[int, str, str]],
) -> dict[str, str]:
    """Parse, validate, authorize, deduplicate, and execute a JSON tool call."""
    step = len(audit_log) + 1

    # Gate 1: Parse untrusted JSON safely without crashing on syntax errors.
    try:
        payload = json.loads(raw_json_call)
    except json.JSONDecodeError as exc:
        audit_log.append((step, "<invalid_json>", "error_json"))
        return {"role": "tool", "content": f"ERROR: Malformed JSON tool call ({exc.msg})"}

    # Gate 2: Validate payload is a JSON object (`dict`) containing a `"tool"` key.
    if not isinstance(payload, dict) or "tool" not in payload:
        audit_log.append((step, "<missing_tool>", "error_schema"))
        return {"role": "tool", "content": "ERROR: JSON payload must contain 'tool' key"}

    tool_name = str(payload["tool"])
    args = payload.get("args", {})
    # Gate 3: Ensure `"args"` is a JSON object (`dict`) before passing it to any tool function.
    if not isinstance(args, dict):
        audit_log.append((step, tool_name, "error_args"))
        return {"role": "tool", "content": "ERROR: 'args' must be a JSON object"}

    # Gate 4: Reject unknown / hallucinated tool names.
    if tool_name not in registry:
        audit_log.append((step, tool_name, "error_unknown_tool"))
        return {"role": "tool", "content": f"ERROR: Unknown tool '{tool_name}'"}

    # Gate 5: Enforce RBAC permissions via O(1) set membership.
    if tool_name not in allowed_tools:
        audit_log.append((step, tool_name, "denied_rbac"))
        return {"role": "tool", "content": f"DENIED: Tool '{tool_name}' not permitted for role"}

    # Gate 6: Canonicalize JSON with `sort_keys=True` so key ordering differences still deduplicate.
    canonical_key = json.dumps({"tool": tool_name, "args": args}, sort_keys=True)
    if canonical_key in seen_calls:
        audit_log.append((step, tool_name, "skipped_duplicate"))
        return {"role": "tool", "content": f"SKIPPED: Duplicate call to '{tool_name}'"}

    seen_calls.add(canonical_key)
    output = registry[tool_name](args)
    audit_log.append((step, tool_name, "ok"))
    return {"role": "tool", "content": output}


def main() -> None:
    """Simulate a multi-call incident-analyst session and print audit + budgeted context."""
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
        '{"tool": "query_metrics", "args": {"service": "checkout-api"}}',   # duplicate call
        '{"tool": "restart_service", "args": {"service": "checkout-api"}}', # denied by RBAC
        '{"tool": "search_runbook", "args": {"topic": "latency"}}',
        "{bad json",                                                         # malformed JSON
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
