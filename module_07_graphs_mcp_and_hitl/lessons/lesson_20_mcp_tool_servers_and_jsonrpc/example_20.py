"""Lesson 20 Example: Decorators & JSON-RPC -> Decoupled MiniMCP Server & Client.

WHAT WE ARE BUILDING:
  A decoupled `MiniMCPServer` ("hands") and `MiniMCPClient` ("brain") that
  communicate strictly over JSON-RPC 2.0 strings (`tools/list` & `tools/call`):
  - Part A: How a Python `@decorator(arg)` factory uses a closure to register
    functions in a dictionary at definition time while returning `fn` unchanged.
  - Part B: A full MCP server/client pair using `@dataclass`, `fn.__doc__`,
    `**args` unpacking, and `-32601`/`-32602` JSON-RPC error codes.

WHY IT MATTERS:
  Separating tools into an MCP server lets any agent (CLI, Slack, LangGraph)
  discover schemas dynamically and invoke tools without duplicating wrappers or
  holding raw API credentials in the agent process.

HOW IT WORKS:
  1. `@server.tool(...)` captures tool metadata + `fn.__doc__` in `MCPToolDef`.
  2. `MiniMCPClient._send()` serializes requests with `json.dumps` and parses
     responses with `json.loads`, enforcing a clean JSON-only wire boundary.
  3. `MiniMCPServer.handle_json()` routes `tools/list`, `tools/call`, or `-32601`.

Run this file:
    python module_07_graphs_mcp_and_hitl/lessons/lesson_20_mcp_tool_servers_and_jsonrpc/example_20.py
"""

# `json` converts Python dicts/lists <-> JSON strings across the client/server boundary.
import json
# `@dataclass` auto-generates `__init__` and `__repr__` for data-holder classes.
from dataclasses import dataclass
from typing import Callable


@dataclass
class MCPToolDef:
    """Metadata and callable stored for a single registered MCP tool."""

    name: str
    description: str
    # `tuple[str, ...]` means a variable-length tuple of strings (0, 1, or more).
    required_args: tuple[str, ...]
    risk: str
    # `Callable[..., str]` accepts any positional/keyword args (`...`) and returns `str`.
    fn: Callable[..., str]


class MiniMCPServer:
    """Self-contained JSON-RPC 2.0 MCP tool server (mirrors Python FastMCP)."""

    def __init__(self, server_name: str) -> None:
        self.server_name = server_name
        # Registry mapping tool name -> MCPToolDef metadata + callable.
        self._tools: dict[str, MCPToolDef] = {}

    def tool(self, name: str, required_args: tuple[str, ...] = (), risk: str = "low") -> Callable:
        """Decorator factory: `@server.tool(...)` configures and returns `decorator(fn)`."""

        # Level 2: `decorator` receives the target function `fn` right after `def ...:`.
        # Because `decorator` is defined inside `tool`, it is a closure capturing
        # `self`, `name`, `required_args`, and `risk`.
        def decorator(fn: Callable[..., str]) -> Callable[..., str]:
            # Read the function's docstring (`fn.__doc__`); fall back to a default label
            # if no docstring was provided (`or ""` avoids calling `.strip()` on `None`).
            desc = (fn.__doc__ or "").strip() or f"Execute {name}"
            self._tools[name] = MCPToolDef(
                name=name,
                description=desc,
                required_args=required_args,
                risk=risk,
                fn=fn,
            )
            return fn  # Always return the original function so normal calls still work!

        return decorator

    def handle_json(self, raw_request: str) -> str:
        """Parse one JSON-RPC 2.0 request string and return a JSON-RPC 2.0 response string."""
        req = json.loads(raw_request)
        req_id = req.get("id")
        method = req.get("method")
        params = req.get("params", {})

        # 1. Discovery endpoint: return JSON-safe metadata only (never include `t.fn`).
        if method == "tools/list":
            listed = [
                {
                    "name": t.name,
                    "description": t.description,
                    # Convert tuple -> list so schema output is clean JSON array syntax.
                    "required_args": list(t.required_args),
                    "risk": t.risk,
                }
                for t in self._tools.values()
            ]
            return json.dumps({"jsonrpc": "2.0", "id": req_id, "result": {"tools": listed}})

        # 2. Execution endpoint: validate tool name and required args, then unpack `**args`.
        if method == "tools/call":
            tool_name = str(params.get("name", ""))
            args = params.get("arguments", {})
            spec = self._tools.get(tool_name)
            if spec is None:
                # JSON-RPC 2.0 standard code -32602 = Invalid params.
                return json.dumps(
                    {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": f"Unknown tool '{tool_name}'"}}
                )
            # List comprehension checks which required keys are absent from `args`.
            missing = [arg for arg in spec.required_args if arg not in args]
            if missing:
                return json.dumps(
                    {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "error": {"code": -32602, "message": f"Missing required args: {missing}"},
                    }
                )
            # `**args` unpacks `{"service": "checkout"}` into `spec.fn(service="checkout")`.
            output = spec.fn(**args)
            return json.dumps({"jsonrpc": "2.0", "id": req_id, "result": {"content": output}})

        # 3. Any unrecognized RPC method returns JSON-RPC 2.0 standard code -32601 (Method not found).
        return json.dumps({"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown method '{method}'"}})


class MiniMCPClient:
    """Agent-side MCP client communicating purely over JSON-RPC strings."""

    def __init__(self, server: MiniMCPServer) -> None:
        self._server = server
        self._next_id = 0

    # `dict[str, object] | None = None` is a Python 3.10+ union type: either a dict or None.
    def _send(self, method: str, params: dict[str, object] | None = None) -> dict[str, object]:
        """Wrap `method` and `params` in a JSON-RPC 2.0 envelope and send as raw JSON."""
        self._next_id += 1
        # `params or {}` substitutes an empty dict when `params` is `None`.
        req = json.dumps({"jsonrpc": "2.0", "id": self._next_id, "method": method, "params": params or {}})
        raw_resp = self._server.handle_json(req)
        return dict(json.loads(raw_resp))

    def list_tools(self) -> list[dict[str, object]]:
        """Discover available tool schemas via `tools/list`."""
        resp = self._send("tools/list")
        # `# type: ignore[index]` tells static type checkers we know `resp["result"]` is a dict.
        return list(resp["result"]["tools"])  # type: ignore[index]

    def call_tool(self, name: str, arguments: dict[str, object]) -> dict[str, object]:
        """Invoke a remote tool by name via `tools/call`."""
        return self._send("tools/call", {"name": name, "arguments": arguments})


def main() -> None:
    # ------------------------------------------------------------------
    # PART A: Simple Decorator Registration Basics
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE @DECORATOR BASICS ===")
    commands: dict[str, Callable[[str], str]] = {}

    def command(cmd_name: str):
        # Inner function `wrap` closes over `cmd_name` and `commands`.
        def wrap(fn):
            commands[cmd_name] = fn
            return fn
        return wrap

    # `@command("hello")` is equivalent to: `say_hello = command("hello")(say_hello)`.
    @command("hello")
    def say_hello(user: str) -> str:
        return f"Hi, {user}!"

    print("Registered commands:", list(commands.keys()))
    print("Called via registry:", commands["hello"]("Asha"), "\n")

    # ------------------------------------------------------------------
    # PART B: Decoupled MiniMCPServer & MiniMCPClient Over JSON-RPC
    # ------------------------------------------------------------------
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


if __name__ == "__main__":
    main()
