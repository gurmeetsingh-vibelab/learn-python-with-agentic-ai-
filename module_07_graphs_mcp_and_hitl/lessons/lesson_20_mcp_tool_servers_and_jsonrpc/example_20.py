"""Lesson 20 Example: Decorators & JSON-RPC -> Decoupled MiniMCP Server & Client.

Run this file:
    python module_07_graphs_mcp_and_hitl/lessons/lesson_20_mcp_tool_servers_and_jsonrpc/example_20.py
"""

import json
from dataclasses import dataclass
from typing import Callable


@dataclass
class MCPToolDef:
    name: str
    description: str
    required_args: tuple[str, ...]
    risk: str
    fn: Callable[..., str]


class MiniMCPServer:
    """Self-contained JSON-RPC 2.0 MCP tool server (mirrors Python FastMCP)."""

    def __init__(self, server_name: str) -> None:
        self.server_name = server_name
        self._tools: dict[str, MCPToolDef] = {}

    def tool(self, name: str, required_args: tuple[str, ...] = (), risk: str = "low") -> Callable:
        def decorator(fn: Callable[..., str]) -> Callable[..., str]:
            desc = (fn.__doc__ or "").strip() or f"Execute {name}"
            self._tools[name] = MCPToolDef(
                name=name,
                description=desc,
                required_args=required_args,
                risk=risk,
                fn=fn,
            )
            return fn  # Always return original function!

        return decorator

    def handle_json(self, raw_request: str) -> str:
        req = json.loads(raw_request)
        req_id = req.get("id")
        method = req.get("method")
        params = req.get("params", {})

        if method == "tools/list":
            listed = [
                {
                    "name": t.name,
                    "description": t.description,
                    "required_args": list(t.required_args),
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
                    {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "error": {"code": -32602, "message": f"Missing required args: {missing}"},
                    }
                )
            output = spec.fn(**args)
            return json.dumps({"jsonrpc": "2.0", "id": req_id, "result": {"content": output}})

        return json.dumps({"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown method '{method}'"}})


class MiniMCPClient:
    """Agent-side MCP client communicating purely over JSON-RPC strings."""

    def __init__(self, server: MiniMCPServer) -> None:
        self._server = server
        self._next_id = 0

    def _send(self, method: str, params: dict[str, object] | None = None) -> dict[str, object]:
        self._next_id += 1
        req = json.dumps({"jsonrpc": "2.0", "id": self._next_id, "method": method, "params": params or {}})
        raw_resp = self._server.handle_json(req)
        return dict(json.loads(raw_resp))

    def list_tools(self) -> list[dict[str, object]]:
        resp = self._send("tools/list")
        return list(resp["result"]["tools"])  # type: ignore[index]

    def call_tool(self, name: str, arguments: dict[str, object]) -> dict[str, object]:
        return self._send("tools/call", {"name": name, "arguments": arguments})


def main() -> None:
    # ------------------------------------------------------------------
    # PART A: Simple Decorator Registration Basics
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE @DECORATOR BASICS ===")
    commands: dict[str, Callable[[str], str]] = {}

    def command(cmd_name: str):
        def wrap(fn):
            commands[cmd_name] = fn
            return fn
        return wrap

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
