"""Lesson 20 Exercise: Build a JSON-RPC MCP Tool Server with @tool Decorator.

Goal:
Practice writing a `@server.tool(...)` decorator and dispatching `tools/list` and
`tools/call` JSON-RPC requests with proper error responses.

How to solve:
1. Complete `MCPToolServer` (`tool` and `handle_request`).
2. Run this file to verify:
       python module_07_graphs_mcp_and_hitl/lessons/lesson_20_mcp_tool_servers_and_jsonrpc/exercise_20.py
"""

from typing import Callable


class MCPToolServer:
    def __init__(self) -> None:
        self._tools: dict[str, dict[str, object]] = {}

    def tool(self, name: str, description: str) -> Callable:
        """Return a decorator that registers `fn` under `name` with `description`."""
        # TODO: Define inner `decorator(fn)` saving {"name": name, "description": description, "fn": fn}
        raise NotImplementedError("Implement MCPToolServer.tool()")

    def handle_request(self, request: dict[str, object]) -> dict[str, object]:
        """Handle JSON-RPC 2.0 requests for 'tools/list' and 'tools/call'.

        Step-by-step hints:
        1. Extract `req_id = request.get("id")`, `method = request.get("method")`, `params = request.get("params", {})`.
        2. If `method == "tools/list"`:
           return `{"jsonrpc": "2.0", "id": req_id, "result": {"tools": [{"name": ..., "description": ...}, ...]}}`
        3. If `method == "tools/call"`:
           - Read `tool_name = params.get("name")` and `args = params.get("arguments", {})`.
           - If `tool_name not in self._tools`: return error dict with `code: -32602`.
           - Call `fn(**args)` inside `try / except TypeError as exc:` (returning `code: -32602` on bad args).
           - Return `{"jsonrpc": "2.0", "id": req_id, "result": {"content": output}}`.
        4. Otherwise return error dict with `code: -32601`.
        """
        # TODO: Implement handle_request
        raise NotImplementedError("Implement MCPToolServer.handle_request()")


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    srv = MCPToolServer()

    @srv.tool("add", "Add two integers")
    def add(a: int, b: int) -> int:
        return a + b

    assert add(2, 3) == 5  # Decorator must return the original function!

    listed = srv.handle_request({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    assert listed["result"] == {"tools": [{"name": "add", "description": "Add two integers"}]}

    called = srv.handle_request(
        {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "add", "arguments": {"a": 4, "b": 6}}}
    )
    assert called["result"] == {"content": 10}

    bad_tool = srv.handle_request(
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "missing", "arguments": {}}}
    )
    assert bad_tool["error"]["code"] == -32602  # type: ignore[index]

    bad_method = srv.handle_request({"jsonrpc": "2.0", "id": 4, "method": "unknown/method"})
    assert bad_method["error"]["code"] == -32601  # type: ignore[index]
    print("All Lesson 20 checks passed!")


if __name__ == "__main__":
    run_checks()
