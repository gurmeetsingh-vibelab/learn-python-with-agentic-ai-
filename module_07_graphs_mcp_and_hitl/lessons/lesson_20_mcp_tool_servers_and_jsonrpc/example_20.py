"""Lesson 20 Example: Decorators & JSON-RPC -> Decoupled MiniMCP Server & Client.

THE BIG PICTURE:
  This is Step 2 of 3 for Module 07's **MCP & HITL Ops Agent** (`project_mcp_hitl_ops_agent`).
  Step 1 built the cyclic state graph; Step 2 (here) decouples ops tools behind a
  JSON-RPC 2.0 MCP server/client boundary; Step 3 adds SQLite HITL approval gates.

THE PROBLEM WE ARE SOLVING:
  Hardcoding tool functions inside an agent ties credentials and schemas to one
  process. An MCP server lets any agent discover tool schemas via `tools/list`
  and invoke them via `tools/call` over a clean JSON-only wire boundary.

HOW IT WORKS:
  - Part A: An `@ops_tool(name)` decorator factory registers an ops-health check
    function in a dict via a closure while returning `fn` unchanged.
  - Part B: `MiniMCPServer` & `MiniMCPClient` using `@dataclass`, `fn.__doc__`,
    `**args` unpacking, and `-32601`/`-32602` JSON-RPC error codes.

Run:
    python module_07_graphs_mcp_and_hitl/lessons/lesson_20_mcp_tool_servers_and_jsonrpc/example_20.py
"""

import json  # Serializes Python dicts <-> JSON strings across the wire boundary.
import sys
from dataclasses import dataclass  # Auto-generates `__init__` and `__repr__`.
from typing import Callable


@dataclass
class MCPToolDef:
    """Metadata and callable stored for a single registered MCP tool."""

    name: str
    description: str
    required_args: tuple[str, ...]  # Variable-length tuple of required arg names.
    risk: str
    fn: Callable[..., str]  # Accepts any keyword args (`...`) and returns `str`.


class MiniMCPServer:
    """Self-contained JSON-RPC 2.0 MCP tool server (mirrors Python FastMCP)."""

    def __init__(self, server_name: str) -> None:
        self.server_name = server_name
        self._tools: dict[str, MCPToolDef] = {}

    def tool(self, name: str, required_args: tuple[str, ...] = (), risk: str = "low") -> Callable:
        """Decorator factory: `@server.tool(...)` configures and returns `decorator(fn)`."""

        # Closure captures `self`, `name`, `required_args`, and `risk`.
        def decorator(fn: Callable[..., str]) -> Callable[..., str]:
            desc = (fn.__doc__ or "").strip() or f"Execute {name}"
            self._tools[name] = MCPToolDef(
                name=name, description=desc, required_args=required_args, risk=risk, fn=fn
            )
            return fn  # Return original function unchanged so normal calls still work.

        return decorator

    def handle_json(self, raw_request: str) -> str:
        """Parse one JSON-RPC 2.0 request string and return a JSON-RPC 2.0 response string."""
        req = json.loads(raw_request)
        req_id, method, params = req.get("id"), req.get("method"), req.get("params", {})

        if method == "tools/list":
            listed = [
                {
                    "name": t.name,
                    "description": t.description,
                    "required_args": list(t.required_args),  # Tuple -> JSON array.
                    "risk": t.risk,
                }
                for t in self._tools.values()
            ]
            return json.dumps({"jsonrpc": "2.0", "id": req_id, "result": {"tools": listed}})

        if method == "tools/call":
            tool_name = str(params.get("name", ""))
            args = params.get("arguments", {})
            spec = self._tools.get(tool_name)
            if spec is None:
                return json.dumps(
                    {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": f"Unknown tool '{tool_name}'"}}
                )
            missing = [arg for arg in spec.required_args if arg not in args]
            if missing:
                return json.dumps(
                    {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": f"Missing required args: {missing}"}}
                )
            # `**args` unpacks `{"service": "checkout"}` into `spec.fn(service="checkout")`.
            return json.dumps({"jsonrpc": "2.0", "id": req_id, "result": {"content": spec.fn(**args)}})

        # Standard JSON-RPC 2.0 code -32601 = Method not found.
        return json.dumps({"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown method '{method}'"}})


class MiniMCPClient:
    """Agent-side MCP client communicating purely over JSON-RPC strings."""

    def __init__(self, server: MiniMCPServer) -> None:
        self._server = server
        self._next_id = 0

    def _send(self, method: str, params: dict[str, object] | None = None) -> dict[str, object]:
        self._next_id += 1
        req = json.dumps({"jsonrpc": "2.0", "id": self._next_id, "method": method, "params": params or {}})
        return dict(json.loads(self._server.handle_json(req)))

    def list_tools(self) -> list[dict[str, object]]:
        """Discover available tool schemas via `tools/list`."""
        return list(self._send("tools/list")["result"]["tools"])  # type: ignore[index]

    def call_tool(self, name: str, arguments: dict[str, object]) -> dict[str, object]:
        """Invoke a remote tool by name via `tools/call`."""
        return self._send("tools/call", {"name": name, "arguments": arguments})


def interactive_sandbox(client: MiniMCPClient) -> None:
    """Let the learner invoke MCP tools over JSON-RPC interactively."""
    print("\n--- INTERACTIVE MCP SANDBOX (Enter for defaults, 'q' to quit) ---")
    while True:
        try:
            tool = input("Tool name [read_metrics / restart_service]: ").strip()
            if tool.lower() == "q":
                break
            tool = tool or "read_metrics"
            svc = input("Argument 'service' (blank to test missing arg) [checkout]: ").strip()
            if svc.lower() == "q":
                break
        except (EOFError, KeyboardInterrupt):
            print("\nExiting sandbox.")
            break
        args = {"service": svc} if svc else {}
        print("JSON-RPC response:", client.call_tool(tool, args))


def main() -> None:
    # PART A: Ops-Tool Decorator Registration Basics
    print("=== PART A: OPS @DECORATOR REGISTRATION BASICS ===")
    ops_tools: dict[str, Callable[[str], str]] = {}

    def ops_tool(tool_name: str):
        # Inner `wrap` closes over `tool_name` and `ops_tools`.
        def wrap(fn: Callable[[str], str]) -> Callable[[str], str]:
            ops_tools[tool_name] = fn
            return fn

        return wrap

    # `@ops_tool("check_health")` == `check_health = ops_tool("check_health")(check_health)`.
    @ops_tool("check_health")
    def check_health(service: str) -> str:
        return f"{service}: status=degraded, error_rate=11%"

    print("Registered ops tools:", list(ops_tools.keys()))
    print("Called via registry :", ops_tools["check_health"]("checkout-api"), "\n")

    # PART B: Decoupled MiniMCPServer & MiniMCPClient Over JSON-RPC
    print("=== PART B: MCP SERVER & CLIENT OVER JSON-RPC ===")
    server = MiniMCPServer("ops-tools-mcp")

    @server.tool("read_metrics", required_args=("service",), risk="low")
    def read_metrics(service: str) -> str:
        """Read current error rate and p95 latency for a service."""
        return f"{service}: error_rate=11%, p95=610ms"

    @server.tool("restart_service", required_args=("service",), risk="high")
    def restart_service(service: str) -> str:
        """Restart a production microservice (requires HITL approval)."""
        return f"Restarted '{service}'."

    client = MiniMCPClient(server)
    print("Discovered MCP tools:", client.list_tools())
    print("Valid call   :", client.call_tool("read_metrics", {"service": "checkout"}))
    print("Missing arg  :", client.call_tool("read_metrics", {}))
    print("Unknown tool :", client.call_tool("drop_db", {}))

    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_sandbox(client)


if __name__ == "__main__":
    main()
