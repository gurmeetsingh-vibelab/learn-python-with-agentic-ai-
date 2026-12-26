# Lesson 70 Example: MCP Servers & Clients
# Implements a decoupled MCPServer and MCPClient communicating strictly via JSON-RPC 2.0.

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
import json
from typing import Any

JSONRPC_VERSION = "2.0"
METHOD_NOT_FOUND = -32601
INVALID_PARAMS = -32602
MCP_PROTOCOL_VERSION = "2024-11-05"

ToolHandler = Callable[[dict[str, Any]], str]


@dataclass(frozen=True)
class MCPTool:
    name: str
    description: str
    input_schema: dict[str, Any]
    handler: ToolHandler

    def to_descriptor(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "inputSchema": self.input_schema,
        }


class MCPServer:
    """Minimal MCP tool server handling initialize, tools/list, and tools/call."""

    def __init__(self, name: str, version: str = "1.0.0") -> None:
        self.name = name
        self.version = version
        self._tools: dict[str, MCPTool] = {}

    def register_tool(
        self,
        name: str,
        description: str,
        input_schema: dict[str, Any],
        handler: ToolHandler,
    ) -> None:
        self._tools[name] = MCPTool(name, description, input_schema, handler)

    def _validate_args(self, tool: MCPTool, arguments: dict[str, Any]) -> str | None:
        required = tool.input_schema.get("required", [])
        properties = tool.input_schema.get("properties", {})
        for field_name in required:
            if field_name not in arguments:
                return f"Missing required argument: {field_name}"
        type_map: dict[str, type | tuple[type, ...]] = {
            "string": str,
            "integer": int,
            "number": (int, float),
            "boolean": bool,
        }
        for key, value in arguments.items():
            expected = properties.get(key, {}).get("type")
            py_type = type_map.get(expected) if isinstance(expected, str) else None
            if py_type is not None:
                if expected in ("integer", "number") and isinstance(value, bool):
                    return f"Argument {key!r} must be {expected}, got bool"
                if not isinstance(value, py_type):
                    return f"Argument {key!r} must be {expected}, got {type(value).__name__}"
        return None

    def handle_json(self, raw_request: str) -> str:
        """Accept one JSON-RPC 2.0 string and return one JSON-RPC 2.0 string."""
        req = json.loads(raw_request)
        req_id = req.get("id")
        method = req.get("method")
        params = req.get("params", {})

        if method == "initialize":
            return json.dumps({
                "jsonrpc": JSONRPC_VERSION,
                "id": req_id,
                "result": {
                    "protocolVersion": MCP_PROTOCOL_VERSION,
                    "serverInfo": {"name": self.name, "version": self.version},
                    "capabilities": {"tools": {}},
                },
            })

        if method == "tools/list":
            return json.dumps({
                "jsonrpc": JSONRPC_VERSION,
                "id": req_id,
                "result": {"tools": [t.to_descriptor() for t in self._tools.values()]},
            })

        if method == "tools/call":
            tool_name = params.get("name")
            arguments = params.get("arguments", {})
            tool = self._tools.get(tool_name)
            if tool is None:
                return json.dumps({
                    "jsonrpc": JSONRPC_VERSION,
                    "id": req_id,
                    "error": {"code": INVALID_PARAMS, "message": f"Unknown tool: {tool_name}"},
                })
            error_msg = self._validate_args(tool, arguments)
            if error_msg is not None:
                return json.dumps({
                    "jsonrpc": JSONRPC_VERSION,
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": error_msg}],
                        "isError": True,
                    },
                })
            output = tool.handler(arguments)
            return json.dumps({
                "jsonrpc": JSONRPC_VERSION,
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": output}],
                    "isError": False,
                },
            })

        return json.dumps({
            "jsonrpc": JSONRPC_VERSION,
            "id": req_id,
            "error": {"code": METHOD_NOT_FOUND, "message": f"Method not found: {method}"},
        })


class MCPClient:
    """Decoupled MCP client talking only through a string transport callable."""

    def __init__(self, transport: Callable[[str], str]) -> None:
        self._transport = transport
        self._next_id = 1

    def _rpc(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        req_id = self._next_id
        self._next_id += 1
        envelope = {
            "jsonrpc": JSONRPC_VERSION,
            "id": req_id,
            "method": method,
            "params": params if params is not None else {},
        }
        raw_response = self._transport(json.dumps(envelope))
        response = json.loads(raw_response)
        if "error" in response:
            err = response["error"]
            raise RuntimeError(f"MCP error {err['code']}: {err['message']}")
        return response["result"]

    def initialize(self) -> dict[str, Any]:
        return self._rpc(
            "initialize",
            {"clientInfo": {"name": "demo-agent", "version": "0.1.0"}},
        )

    def list_tools(self) -> list[dict[str, Any]]:
        return self._rpc("tools/list")["tools"]

    def call_tool(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        return self._rpc("tools/call", {"name": name, "arguments": arguments})


def build_ops_server() -> MCPServer:
    server = MCPServer(name="ops-sandbox-mcp", version="1.2.0")
    services = {"payments": "degraded (HTTP 503)", "auth": "healthy", "search": "healthy"}

    server.register_tool(
        name="check_service",
        description="Return current health status for a named service.",
        input_schema={
            "type": "object",
            "properties": {"service": {"type": "string"}},
            "required": ["service"],
        },
        handler=lambda args: f"{args['service']}: {services.get(args['service'], 'unknown')}",
    )
    server.register_tool(
        name="restart_service",
        description="Simulate restarting a service replica count.",
        input_schema={
            "type": "object",
            "properties": {
                "service": {"type": "string"},
                "replicas": {"type": "integer"},
            },
            "required": ["service", "replicas"],
        },
        handler=lambda args: f"Restarted {args['service']} with {args['replicas']} replicas.",
    )
    return server


def main() -> None:
    server = build_ops_server()
    # Transport seam: in production this can be stdio subprocess pipes or HTTP/SSE.
    client = MCPClient(transport=server.handle_json)

    init_info = client.initialize()
    print("Connected to:", init_info["serverInfo"]["name"], "v" + init_info["serverInfo"]["version"])
    print("Protocol:    ", init_info["protocolVersion"])

    tools = client.list_tools()
    print("\nDiscovered tools:", [t["name"] for t in tools])

    res_ok = client.call_tool("check_service", {"service": "payments"})
    print("check_service:", res_ok)

    res_bad = client.call_tool("restart_service", {"service": "payments", "replicas": "two"})
    print("schema guard: ", res_bad)


if __name__ == "__main__":
    main()
