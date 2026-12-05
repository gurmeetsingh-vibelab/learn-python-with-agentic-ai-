"""Lesson 20 Exercise: Build a JSON-RPC MCP Tool Server with @tool Decorator.

THE BIG PICTURE:
  This is Step 2 of 3 for Module 07's **MCP & HITL Ops Agent** (`project_mcp_hitl_ops_agent`).
  You are building the JSON-RPC 2.0 tool server that exposes ops tools (`tools/list`
  and `tools/call`) so the Lesson 19 graph can discover and call them cleanly.

THE PROBLEM WE ARE SOLVING:
  Every MCP server (including `FastMCP`) relies on two core mechanics: a decorator
  closure that registers functions without replacing them, and a JSON-RPC router
  that maps invalid methods/params to `-32601` and `-32602`.

HOW IT WORKS:
  1. `tool()` returns `decorator(fn)` which stores `{"name", "description", "fn"}`
     in `self._tools[name]` and returns `fn` unchanged.
  2. `handle_request()` handles `tools/list` (excluding `"fn"`), `tools/call`
     (unpacking `fn(**args)` inside `try / except TypeError`), and `-32601`.

Worked usage example (once implemented):
    >>> srv = MCPToolServer()
    >>> @srv.tool("echo", "Echo a message")
    ... def echo(msg: str) -> str:
    ...     return msg
    >>> srv.handle_request({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
    ...                     "params": {"name": "echo", "arguments": {"msg": "hi"}}})
    {'jsonrpc': '2.0', 'id': 1, 'result': {'content': 'hi'}}
"""

import sys
from typing import Callable


class MCPToolServer:
    """In-memory JSON-RPC 2.0 tool registry and dispatcher."""

    def __init__(self) -> None:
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
           (Exclude `"fn"` from each returned dict!)
        3. If `method == "tools/call"`:
           - Read `tool_name = params.get("name")` and `args = params.get("arguments", {})`.
           - If `tool_name not in self._tools`: return error dict with `code: -32602`.
           - Call `fn(**args)` inside `try / except TypeError as exc:` (returning `code: -32602` on bad args).
           - Return `{"jsonrpc": "2.0", "id": req_id, "result": {"content": output}}`.
        4. Otherwise return error dict with `code: -32601`.
        """
        # TODO: Implement handle_request
        raise NotImplementedError("Implement MCPToolServer.handle_request()")


def run_checks() -> MCPToolServer:
    """Self-test checks: verify MCPToolServer with friendly pass/fail output."""
    try:
        srv = MCPToolServer()

        @srv.tool("add", "Add two integers")
        def add(a: int, b: int) -> int:
            return a + b

        assert add(2, 3) == 5, "Decorator must return original function"
        print("[PASS] Check 1: @srv.tool returned original function unchanged")

        listed = srv.handle_request({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
        assert listed["result"] == {"tools": [{"name": "add", "description": "Add two integers"}]}
        print("[PASS] Check 2: tools/list returned JSON-safe metadata (no fn)")

        called = srv.handle_request(
            {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "add", "arguments": {"a": 4, "b": 6}}}
        )
        assert called["result"] == {"content": 10}
        print("[PASS] Check 3: tools/call unpacked arguments and returned result")

        bad_tool = srv.handle_request(
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "missing", "arguments": {}}}
        )
        assert bad_tool["error"]["code"] == -32602  # type: ignore[index]
        print("[PASS] Check 4: Unknown tool returned JSON-RPC -32602")

        bad_method = srv.handle_request({"jsonrpc": "2.0", "id": 4, "method": "unknown/method"})
        assert bad_method["error"]["code"] == -32601  # type: ignore[index]
        print("[PASS] Check 5: Unknown method returned JSON-RPC -32601")
    except NotImplementedError as exc:
        print(f"[TODO] {exc} — complete the TODOs in MCPToolServer and re-run.")
        sys.exit(1)
    except AssertionError as exc:
        print(f"[FAIL] {exc}")
        sys.exit(1)
    print("All Lesson 20 checks passed!")
    return srv


def live_demo(srv: MCPToolServer) -> None:
    """Run a short Ops tool discovery & call demo with the learner's server."""
    print("\n--- LIVE SCENARIO DEMO: OPS MCP DISPATCH ---")

    @srv.tool("ping_service", "Check if an ops service responds")
    def ping_service(service: str) -> str:
        return f"{service}: OK (200)"

    print("tools/list:", srv.handle_request({"jsonrpc": "2.0", "id": 10, "method": "tools/list"}))
    print(
        "tools/call:",
        srv.handle_request(
            {"jsonrpc": "2.0", "id": 11, "method": "tools/call", "params": {"name": "ping_service", "arguments": {"service": "auth"}}}
        ),
    )


def interactive_playground(srv: MCPToolServer) -> None:
    """Interactive playground to test tools/call on the learner's server."""
    print("\n--- INTERACTIVE PLAYGROUND (Enter for defaults, 'q' to quit) ---")
    while True:
        try:
            svc = input("Service to ping [checkout-api]: ").strip()
            if svc.lower() == "q":
                break
            svc = svc or "checkout-api"
        except (EOFError, KeyboardInterrupt):
            print("\nExiting playground.")
            break
        resp = srv.handle_request(
            {"jsonrpc": "2.0", "id": 99, "method": "tools/call", "params": {"name": "ping_service", "arguments": {"service": svc}}}
        )
        print("Server response:", resp)


if __name__ == "__main__":
    server = run_checks()
    live_demo(server)
    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_playground(server)
