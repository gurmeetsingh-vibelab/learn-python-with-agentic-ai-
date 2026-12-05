"""Lesson 20 Exercise: Build a JSON-RPC MCP Tool Server with @tool Decorator.

WHAT WE ARE BUILDING:
  An in-memory `MCPToolServer` supporting `@srv.tool(name, description)` and a
  JSON-RPC 2.0 `handle_request()` dispatcher for `tools/list` and `tools/call`.

WHY IT MATTERS:
  Every MCP server (including `FastMCP`) relies on two core mechanics: a
  decorator closure that registers functions without replacing them, and a
  JSON-RPC router that maps invalid methods/params to `-32601` and `-32602`.

HOW IT WORKS:
  1. `tool()` returns `decorator(fn)` which stores `{"name", "description", "fn"}`
     in `self._tools[name]` and returns `fn` unchanged.
  2. `handle_request()` handles `tools/list` (excluding `"fn"`), `tools/call`
     (unpacking `fn(**args)` inside `try / except TypeError`), and `-32601`.

How to solve:
1. Complete `MCPToolServer` (`tool` and `handle_request`).
2. Run this file to verify:
       python module_07_graphs_mcp_and_hitl/lessons/lesson_20_mcp_tool_servers_and_jsonrpc/exercise_20.py

Worked usage example (once implemented):
    >>> srv = MCPToolServer()
    >>> @srv.tool("echo", "Echo a message")
    ... def echo(msg: str) -> str:
    ...     return msg
    >>> srv.handle_request({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
    ...                     "params": {"name": "echo", "arguments": {"msg": "hi"}}})
    {'jsonrpc': '2.0', 'id': 1, 'result': {'content': 'hi'}}
"""

from typing import Callable


class MCPToolServer:
    """In-memory JSON-RPC 2.0 tool registry and dispatcher."""

    def __init__(self) -> None:
        # Maps registered tool name -> {"name": ..., "description": ..., "fn": ...}.
        self._tools: dict[str, dict[str, object]] = {}

    def tool(self, name: str, description: str) -> Callable:
        """Return a decorator that registers `fn` under `name` with `description`.

        Hints:
        1. Define an inner `def decorator(fn):` inside `tool`.
        2. Save `{"name": name, "description": description, "fn": fn}` in `self._tools[name]`.
        3. Return `fn` unchanged so direct Python calls like `add(2, 3)` still work!
        4. Return `decorator` from `tool`.
        """
        # TODO: Define inner `decorator(fn)` saving {"name": name, "description": description, "fn": fn}
        raise NotImplementedError("Implement MCPToolServer.tool()")

    def handle_request(self, request: dict[str, object]) -> dict[str, object]:
        """Handle JSON-RPC 2.0 requests for 'tools/list' and 'tools/call'.

        Step-by-step hints:
        1. Extract `req_id = request.get("id")`, `method = request.get("method")`, `params = request.get("params", {})`.
        2. If `method == "tools/list"`:
           return `{"jsonrpc": "2.0", "id": req_id, "result": {"tools": [{"name": ..., "description": ...}, ...]}}`
           (Important: exclude the Python `"fn"` callable from each returned dict!)
        3. If `method == "tools/call"`:
           - Read `tool_name = params.get("name")` and `args = params.get("arguments", {})`.
           - If `tool_name not in self._tools`: return error dict with `code: -32602` (Invalid params).
           - Call `fn(**args)` inside `try / except TypeError as exc:` (returning `code: -32602` on bad args).
           - Return `{"jsonrpc": "2.0", "id": req_id, "result": {"content": output}}`.
        4. Otherwise return error dict with `code: -32601` (Method not found).
        """
        # TODO: Implement handle_request
        raise NotImplementedError("Implement MCPToolServer.handle_request()")


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    srv = MCPToolServer()

    @srv.tool("add", "Add two integers")
    def add(a: int, b: int) -> int:
        return a + b

    # Check 1: Decorator must return the original function object, not None or a wrapper.
    assert add(2, 3) == 5  # Decorator must return the original function!

    # Check 2: `tools/list` returns only JSON-safe metadata (`name` and `description`, no `fn`).
    listed = srv.handle_request({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    assert listed["result"] == {"tools": [{"name": "add", "description": "Add two integers"}]}

    # Check 3: `tools/call` unpacks `arguments` via `fn(**args)` and wraps the return value.
    called = srv.handle_request(
        {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "add", "arguments": {"a": 4, "b": 6}}}
    )
    assert called["result"] == {"content": 10}

    # Check 4: Unknown tool names must return JSON-RPC error code -32602 (Invalid params).
    bad_tool = srv.handle_request(
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "missing", "arguments": {}}}
    )
    assert bad_tool["error"]["code"] == -32602  # type: ignore[index]

    # Check 5: Unknown JSON-RPC methods must return code -32601 (Method not found).
    bad_method = srv.handle_request({"jsonrpc": "2.0", "id": 4, "method": "unknown/method"})
    assert bad_method["error"]["code"] == -32601  # type: ignore[index]
    print("All Lesson 20 checks passed!")


if __name__ == "__main__":
    run_checks()
