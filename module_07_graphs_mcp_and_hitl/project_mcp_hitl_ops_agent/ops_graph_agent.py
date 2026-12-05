"""Module 07 Project: Decoupled Ops Agent over MCP with State Graph & HITL Gate.

WHAT WE ARE BUILDING:
  A capstone Ops Agent combining all three Module 07 patterns:
  1. `OpsMCPServer` & `MCPClient`: JSON-RPC 2.0 tool server/client boundary.
  2. `OpsCheckpointDB`: Durable SQLite state persistence for pause/resume.
  3. `OpsGraphAgent`: Bounded cyclic remediation (`execute_fix <-> verify`)
     with an idempotent Human-in-the-Loop (HITL) approval gate.

WHY IT MATTERS:
  Separates low-risk read-only diagnosis from high-risk production writes,
  survives process restarts between pause and approval, and recovers from
  partial fixes via a bounded verification loop.

HOW IT WORKS:
  - `start_remediation()` runs `read_logs`/`read_metrics` via MCP and saves a
    `"PAUSED_FOR_APPROVAL"` snapshot with `next_node="execute_fix"`.
  - `resume_remediation()` enforces idempotency (`status == "PAUSED_FOR_APPROVAL"`),
    handles rejection cleanly, or loops `execute_fix <-> verify` up to `max_steps`.
"""

import json
import sqlite3
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable


@dataclass
class MCPTool:
    name: str
    description: str
    risk: str
    fn: Callable[..., str]


class OpsMCPServer:
    """Decoupled JSON-RPC 2.0 MCP Server exposing read and write ops tools."""

    def __init__(self) -> None:
        self._tools: dict[str, MCPTool] = {}

    def tool(self, name: str, risk: str = "low") -> Callable:
        """Decorator factory registering `fn` under `name` with a risk tier."""
        def decorator(fn: Callable[..., str]) -> Callable[..., str]:
            # Extract docstring as MCP schema description; fall back to `name`.
            desc = (fn.__doc__ or "").strip() or name
            self._tools[name] = MCPTool(name=name, description=desc, risk=risk, fn=fn)
            return fn  # Return original function so direct Python calls still work.

        return decorator

    def handle_json(self, raw_request: str) -> str:
        req = json.loads(raw_request)
        req_id = req.get("id")
        method = req.get("method")
        params = req.get("params", {})

        if method == "tools/list":
            tools = [{"name": t.name, "description": t.description, "risk": t.risk} for t in self._tools.values()]
            return json.dumps({"jsonrpc": "2.0", "id": req_id, "result": {"tools": tools}})

        if method == "tools/call":
            name = str(params.get("name", ""))
            args = params.get("arguments", {})
            spec = self._tools.get(name)
            if spec is None:
                return json.dumps({"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": f"Unknown tool '{name}'"}})
            try:
                out = spec.fn(**args)
            except TypeError as exc:
                return json.dumps({"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": str(exc)}})
            return json.dumps({"jsonrpc": "2.0", "id": req_id, "result": {"content": out, "risk": spec.risk}})

        return json.dumps({"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown method '{method}'"}})


class MCPClient:
    """JSON-RPC client talking to an OpsMCPServer."""

    def __init__(self, server: OpsMCPServer) -> None:
        self._server = server
        self._id = 0

    def _rpc(self, method: str, params: dict[str, object] | None = None) -> dict[str, object]:
        self._id += 1
        resp = self._server.handle_json(
            json.dumps({"jsonrpc": "2.0", "id": self._id, "method": method, "params": params or {}})
        )
        return dict(json.loads(resp))

    def list_tools(self) -> list[dict[str, object]]:
        return list(self._rpc("tools/list")["result"]["tools"])  # type: ignore[index]

    def call(self, name: str, arguments: dict[str, object]) -> str:
        resp = self._rpc("tools/call", {"name": name, "arguments": arguments})
        if "error" in resp:
            raise RuntimeError(str(resp["error"]["message"]))  # type: ignore[index]
        return str(resp["result"]["content"])  # type: ignore[index]


class OpsCheckpointDB:
    """SQLite persistence for stateful graph pause/resume."""

    def __init__(self, db_path: Path) -> None:
        self._conn = sqlite3.connect(db_path)
        with self._conn:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS ops_threads (
                    thread_id TEXT PRIMARY KEY,
                    status TEXT NOT NULL,
                    next_node TEXT NOT NULL,
                    state_json TEXT NOT NULL
                )
                """
            )

    def save(self, thread_id: str, status: str, next_node: str, state: dict[str, object]) -> None:
        """Upsert the thread's status, next graph node, and JSON-serialized state."""
        with self._conn:
            # `INSERT OR REPLACE` upserts by `thread_id` (PRIMARY KEY) using `?` placeholders.
            self._conn.execute(
                "INSERT OR REPLACE INTO ops_threads (thread_id, status, next_node, state_json) VALUES (?, ?, ?, ?)",
                (thread_id, status, next_node, json.dumps(state)),
            )

    def load(self, thread_id: str) -> tuple[str, str, dict[str, object]] | None:
        """Load `(status, next_node, state)` for `thread_id`, or `None` if absent."""
        # `(thread_id,)` requires a trailing comma for a 1-element tuple in Python.
        row = self._conn.execute(
            "SELECT status, next_node, state_json FROM ops_threads WHERE thread_id = ?",
            (thread_id,),
        ).fetchone()
        if row is None:
            return None
        return (str(row[0]), str(row[1]), dict(json.loads(row[2])))

    def close(self) -> None:
        self._conn.close()


class OpsGraphAgent:
    """Stateful cyclic graph agent using MCP tools and HITL interrupts."""

    def __init__(self, mcp: MCPClient, db: OpsCheckpointDB) -> None:
        self._mcp = mcp
        self._db = db

    def start_remediation(self, thread_id: str, service: str) -> dict[str, object]:
        """Run read-only diagnosis, propose a fix, and pause at the HITL gate."""
        logs = self._mcp.call("read_logs", {"service": service})
        metrics = self._mcp.call("read_metrics", {"service": service})
        state: dict[str, object] = {
            "service": service,
            "logs": logs,
            "metrics": metrics,
            "proposed_tool": "restart_service",
            "attempts": 0,
            "verified_healthy": False,
            "trace": ["diagnose", "propose_fix", "pause_hitl"],
        }
        self._db.save(thread_id, "PAUSED_FOR_APPROVAL", "execute_fix", state)
        return {"thread_id": thread_id, "status": "PAUSED_FOR_APPROVAL", "state": state}

    def resume_remediation(
        self,
        thread_id: str,
        approved: bool,
        reviewer: str,
        max_steps: int = 8,
    ) -> dict[str, object]:
        """Resume a paused thread: reject cleanly or run cyclic execute <-> verify loop."""
        loaded = self._db.load(thread_id)
        # Missing thread -> KeyError; wrong state (already resolved) -> RuntimeError.
        if loaded is None:
            raise KeyError(f"Unknown thread '{thread_id}'")
        status, next_node, state = loaded
        # Idempotency guard: prevent duplicate approvals or resuming a rejected thread.
        if status != "PAUSED_FOR_APPROVAL":
            raise RuntimeError(f"Thread '{thread_id}' is not paused (status={status})")

        if not approved:
            # Shallow-copy trace list before appending so earlier snapshots remain intact.
            state["trace"] = list(state["trace"]) + [f"rejected_by:{reviewer}"]  # type: ignore[arg-type]
            self._db.save(thread_id, "REJECTED", "END", state)
            return {"thread_id": thread_id, "status": "REJECTED", "state": state}

        # Cyclic execute <-> verify loop (simulates needing 2 passes to stabilize)
        current = next_node
        steps = 0
        while current != "END":
            # Check recursion limit BEFORE executing the next node.
            if steps >= max_steps:
                raise RuntimeError("Graph recursion limit reached")
            steps += 1
            if current == "execute_fix":
                attempt = int(state["attempts"]) + 1  # type: ignore[arg-type]
                state["attempts"] = attempt
                action_out = self._mcp.call("restart_service", {"service": state["service"], "flush_cache": attempt >= 2})
                state["last_action"] = action_out
                state["trace"] = list(state["trace"]) + [f"execute_fix#{attempt}"]  # type: ignore[arg-type]
                current = "verify"
            elif current == "verify":
                healthy = int(state["attempts"]) >= 2  # type: ignore[arg-type]
                state["verified_healthy"] = healthy
                state["trace"] = list(state["trace"]) + [f"verify(ok={healthy})"]  # type: ignore[arg-type]
                current = "END" if healthy else "execute_fix"

        state["approved_by"] = reviewer
        self._db.save(thread_id, "COMPLETED", "END", state)
        return {"thread_id": thread_id, "status": "COMPLETED", "state": state}


def build_demo_mcp_server() -> OpsMCPServer:
    srv = OpsMCPServer()

    @srv.tool("read_logs", risk="low")
    def read_logs(service: str) -> str:
        """Read recent error logs for a service."""
        return f"{service}: 503 worker pool exhausted"

    @srv.tool("read_metrics", risk="low")
    def read_metrics(service: str) -> str:
        """Read latency and error metrics."""
        return f"{service}: p95=840ms, err=14%"

    @srv.tool("restart_service", risk="high")
    def restart_service(service: str, flush_cache: bool = False) -> str:
        """Restart a service and optionally flush its edge cache."""
        return f"Restarted {service} (flush_cache={flush_cache})"

    return srv


def main() -> None:
    mcp_client = MCPClient(build_demo_mcp_server())
    print("Discovered MCP tools:", [t["name"] for t in mcp_client.list_tools()])

    with tempfile.TemporaryDirectory() as tmp:
        db = OpsCheckpointDB(Path(tmp) / "ops_graph.db")
        agent = OpsGraphAgent(mcp_client, db)

        paused = agent.start_remediation("thread-ops-1", "checkout-api")
        print("Step 1 (Paused):", paused["status"], "| trace:", paused["state"]["trace"])  # type: ignore[index]

        done = agent.resume_remediation("thread-ops-1", approved=True, reviewer="sre-alice")
        print("Step 2 (Resumed):", done["status"], "| trace:", done["state"]["trace"])  # type: ignore[index]
        db.close()


if __name__ == "__main__":
    main()
