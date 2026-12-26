# Lesson 46 Example: Type Hints, Unions, Literals & Tool Contracts
# Python 3.11+ compatible (uses `str | None` and assignment-style type aliases).

from collections.abc import Callable
from typing import Literal, TypedDict, get_type_hints

# --- 1. Reusable Type Aliases (3.11+ compatible) ---
# Note: In Python 3.12+ you can also write `type ToolFn = ...`.
Role = Literal["system", "user", "assistant", "tool"]
ToolResult = dict[str, object]
ToolFn = Callable[[dict[str, object]], ToolResult]
ToolRegistry = dict[str, ToolFn]


class AgentState(TypedDict):
    """Explicit shape for agent run state passed across steps."""

    goal: str
    messages: list[dict[str, str]]
    steps_taken: int
    last_error: str | None


# --- 2. Typed Tool Functions ---
def search_docs(args: dict[str, object]) -> ToolResult:
    """Look up internal runbooks matching a query string."""
    query = str(args.get("query", "")).strip()
    if not query:
        return {"ok": False, "error": "Missing required 'query'"}
    return {
        "ok": True,
        "query": query,
        "hits": [f"runbook:{query.lower()}_guide.md"],
    }


def calculate_sla(args: dict[str, object]) -> ToolResult:
    """Calculate allowed downtime minutes from an uptime percentage."""
    raw_uptime = args.get("uptime_pct")
    if not isinstance(raw_uptime, (int, float)) or isinstance(raw_uptime, bool):
        return {"ok": False, "error": "'uptime_pct' must be a number"}
    downtime_mins = round((100.0 - float(raw_uptime)) / 100.0 * 43200, 1)
    return {"ok": True, "uptime_pct": float(raw_uptime), "downtime_mins_per_month": downtime_mins}


# --- 3. Functions Using Unions, Literals, Callables & TypedDict ---
def format_message(role: Role, content: str, tool_name: str | None = None) -> dict[str, str]:
    """Build a normalized message dictionary with optional tool metadata."""
    message: dict[str, str] = {"role": role, "content": content}
    if tool_name is not None:
        message["tool_name"] = tool_name
    return message


def invoke_tool(
    registry: ToolRegistry,
    tool_name: str,
    args: dict[str, object],
    state: AgentState,
) -> ToolResult:
    """Execute a registered tool and update AgentState safely."""
    tool_fn: ToolFn | None = registry.get(tool_name)
    state["steps_taken"] += 1

    if tool_fn is None:
        err = f"Unknown tool: {tool_name}"
        state["last_error"] = err
        return {"ok": False, "error": err}

    result = tool_fn(args)
    state["last_error"] = None if result.get("ok") else str(result.get("error"))
    state["messages"].append(format_message("tool", str(result), tool_name=tool_name))
    return result


def main() -> None:
    print("=== Lesson 46: Type Hints, Unions & Literals ===")

    registry: ToolRegistry = {
        "search_docs": search_docs,
        "calculate_sla": calculate_sla,
    }
    state: AgentState = {
        "goal": "Check SLA downtime for 99.9% and find escalation runbook",
        "messages": [format_message("user", "Check 99.9% SLA and runbook")],
        "steps_taken": 0,
        "last_error": None,
    }

    r1 = invoke_tool(registry, "calculate_sla", {"uptime_pct": 99.9}, state)
    r2 = invoke_tool(registry, "search_docs", {"query": "escalation"}, state)
    r3 = invoke_tool(registry, "delete_db", {}, state)

    print("SLA result:", r1)
    print("Search result:", r2)
    print("Missing tool result:", r3)
    print("State summary:", {
        "steps_taken": state["steps_taken"],
        "message_count": len(state["messages"]),
        "last_error": state["last_error"],
    })

    # Runtime inspection: type hints live in __annotations__, NOT enforcement.
    print("format_message hints:", get_type_hints(format_message))
    runtime_demo = format_message("invalid_role", "still runs!")  # type: ignore[arg-type]
    print("Hints do NOT enforce at runtime:", runtime_demo)


if __name__ == "__main__":
    main()
