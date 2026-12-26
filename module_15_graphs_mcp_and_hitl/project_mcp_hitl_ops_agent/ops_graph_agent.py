# Module 15 Project: Decoupled Ops Agent over MCP with SQLite Checkpoints,
# Cyclic StateGraph, and Human-in-the-Loop (HITL) Approval Gate.
# 100% Python standard library — zero external dependencies.

from __future__ import annotations

from collections.abc import Callable
from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timezone
import io
import json
import sqlite3
from typing import Any, Literal
import uuid

END = "__END__"
JSONRPC_VERSION = "2.0"
MCP_PROTOCOL_VERSION = "2024-11-05"

PARSE_ERROR = -32700
INVALID_REQUEST = -32600
METHOD_NOT_FOUND = -32601
INVALID_PARAMS = -32602

RiskLevel = Literal["read_only", "write", "destructive"]
RunStatus = Literal["completed", "interrupted"]


class OpsAgentError(RuntimeError):
    """Base error for the Ops Graph Agent."""


class RecursionLimitError(OpsAgentError):
    """Raised when a cyclic state graph exceeds its max_steps guard."""


class UnknownResumeTokenError(OpsAgentError):
    """Raised when resuming with a token that does not exist."""


class DoubleResumeError(OpsAgentError):
    """Raised when attempting to reuse an already-resolved resume token."""


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# ---------------------------------------------------------------------------
# 1. JSON-RPC 2.0 Framing Helpers
# ---------------------------------------------------------------------------


def encode_frame(payload: dict[str, Any]) -> str:
    """Encode a JSON-RPC dictionary as a compact NDJSON line."""
    return json.dumps(payload, separators=(",", ":")) + "\n"


def decode_frame(raw_line: str) -> dict[str, Any]:
    """Decode one NDJSON line into a dictionary."""
    data = json.loads(raw_line)
    if not isinstance(data, dict):
        raise ValueError("JSON-RPC frame must be a JSON object")
    return data


# ---------------------------------------------------------------------------
# 2. Decoupled MCP Server & Client over NDJSON stdio-style Transport
# ---------------------------------------------------------------------------


ToolHandler = Callable[[dict[str, Any]], str]


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    input_schema: dict[str, Any]
    risk_level: RiskLevel
    handler: ToolHandler

    def descriptor(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "inputSchema": self.input_schema,
            "annotations": {"riskLevel": self.risk_level},
        }


class OpsMCPServer:
    """Sandboxed MCP tool server exposing Ops tools over JSON-RPC 2.0."""

    def __init__(self, name: str = "ops-mcp-server", version: str = "1.0.0") -> None:
        self.name = name
        self.version = version
        self._tools: dict[str, ToolSpec] = {}
        self.executed_calls: list[tuple[str, dict[str, Any]]] = []
        self._service_health: dict[str, str] = {
            "payments": "degraded",
            "auth": "healthy",
            "search": "healthy",
        }
        self._register_defaults()

    def register_tool(self, spec: ToolSpec) -> None:
        self._tools[spec.name] = spec

    def _register_defaults(self) -> None:
        self.register_tool(
            ToolSpec(
                name="check_service",
                description="Inspect current service health status.",
                input_schema={
                    "type": "object",
                    "properties": {"service": {"type": "string"}},
                    "required": ["service"],
                },
                risk_level="read_only",
                handler=lambda args: (
                    f"{args['service']}: "
                    f"{self._service_health.get(args['service'], 'unknown')}"
                ),
            )
        )
        self.register_tool(
            ToolSpec(
                name="query_metrics",
                description="Fetch recent error-rate metrics for a service.",
                input_schema={
                    "type": "object",
                    "properties": {"service": {"type": "string"}},
                    "required": ["service"],
                },
                risk_level="read_only",
                handler=lambda args: (
                    f"{args['service']} error_rate="
                    f"{'18.4%' if self._service_health.get(args['service']) == 'degraded' else '0.1%'}"
                ),
            )
        )
        self.register_tool(
            ToolSpec(
                name="restart_service",
                description="Restart a service cluster and mark it healthy.",
                input_schema={
                    "type": "object",
                    "properties": {
                        "service": {"type": "string"},
                        "replicas": {"type": "integer"},
                    },
                    "required": ["service", "replicas"],
                },
                risk_level="write",
                handler=self._handle_restart,
            )
        )
        self.register_tool(
            ToolSpec(
                name="issue_refund",
                description="Issue a customer refund for an impacted order.",
                input_schema={
                    "type": "object",
                    "properties": {
                        "order_id": {"type": "string"},
                        "amount_usd": {"type": "number"},
                    },
                    "required": ["order_id", "amount_usd"],
                },
                risk_level="write",
                handler=lambda args: (
                    f"Refunded ${float(args['amount_usd']):.2f} for order {args['order_id']}"
                ),
            )
        )
        self.register_tool(
            ToolSpec(
                name="deploy_prod",
                description="Deploy a release tag to production.",
                input_schema={
                    "type": "object",
                    "properties": {
                        "service": {"type": "string"},
                        "version": {"type": "string"},
                    },
                    "required": ["service", "version"],
                },
                risk_level="destructive",
                handler=lambda args: (
                    f"Deployed {args['service']}@{args['version']} to production"
                ),
            )
        )

    def _handle_restart(self, args: dict[str, Any]) -> str:
        service = args["service"]
        replicas = args["replicas"]
        self._service_health[service] = "healthy"
        return f"Restarted {service} ({replicas} replicas); status=healthy"

    def _validate_args(self, spec: ToolSpec, arguments: dict[str, Any]) -> str | None:
        required = spec.input_schema.get("required", [])
        properties = spec.input_schema.get("properties", {})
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
                    return (
                        f"Argument {key!r} must be {expected}, got {type(value).__name__}"
                    )
        return None

    def handle_frame(self, raw_line: str) -> str:
        """Process one NDJSON JSON-RPC request frame and return one NDJSON response."""
        stripped = raw_line.strip()
        if not stripped:
            return encode_frame(
                {
                    "jsonrpc": JSONRPC_VERSION,
                    "id": None,
                    "error": {"code": INVALID_REQUEST, "message": "Empty request frame"},
                }
            )
        try:
            req = decode_frame(stripped)
        except (json.JSONDecodeError, ValueError) as exc:
            return encode_frame(
                {
                    "jsonrpc": JSONRPC_VERSION,
                    "id": None,
                    "error": {"code": PARSE_ERROR, "message": f"Parse error: {exc}"},
                }
            )

        if req.get("jsonrpc") != JSONRPC_VERSION or not isinstance(req.get("method"), str):
            return encode_frame(
                {
                    "jsonrpc": JSONRPC_VERSION,
                    "id": req.get("id"),
                    "error": {"code": INVALID_REQUEST, "message": "Invalid Request"},
                }
            )

        req_id = req.get("id")
        method = req["method"]
        params = req.get("params", {})
        if not isinstance(params, dict):
            return encode_frame(
                {
                    "jsonrpc": JSONRPC_VERSION,
                    "id": req_id,
                    "error": {
                        "code": INVALID_PARAMS,
                        "message": "Invalid params: expected object",
                    },
                }
            )

        if method == "initialize":
            return encode_frame(
                {
                    "jsonrpc": JSONRPC_VERSION,
                    "id": req_id,
                    "result": {
                        "protocolVersion": MCP_PROTOCOL_VERSION,
                        "serverInfo": {"name": self.name, "version": self.version},
                        "capabilities": {"tools": {}},
                    },
                }
            )

        if method == "tools/list":
            return encode_frame(
                {
                    "jsonrpc": JSONRPC_VERSION,
                    "id": req_id,
                    "result": {
                        "tools": [spec.descriptor() for spec in self._tools.values()]
                    },
                }
            )

        if method == "tools/call":
            tool_name = params.get("name")
            arguments = params.get("arguments", {})
            if not isinstance(tool_name, str) or not isinstance(arguments, dict):
                return encode_frame(
                    {
                        "jsonrpc": JSONRPC_VERSION,
                        "id": req_id,
                        "error": {
                            "code": INVALID_PARAMS,
                            "message": "Invalid params for tools/call",
                        },
                    }
                )
            spec = self._tools.get(tool_name)
            if spec is None:
                return encode_frame(
                    {
                        "jsonrpc": JSONRPC_VERSION,
                        "id": req_id,
                        "error": {
                            "code": INVALID_PARAMS,
                            "message": f"Unknown tool: {tool_name}",
                        },
                    }
                )
            error_msg = self._validate_args(spec, arguments)
            if error_msg is not None:
                return encode_frame(
                    {
                        "jsonrpc": JSONRPC_VERSION,
                        "id": req_id,
                        "result": {
                            "content": [{"type": "text", "text": error_msg}],
                            "isError": True,
                        },
                    }
                )
            output = spec.handler(arguments)
            self.executed_calls.append((tool_name, dict(arguments)))
            return encode_frame(
                {
                    "jsonrpc": JSONRPC_VERSION,
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": output}],
                        "isError": False,
                    },
                }
            )

        return encode_frame(
            {
                "jsonrpc": JSONRPC_VERSION,
                "id": req_id,
                "error": {
                    "code": METHOD_NOT_FOUND,
                    "message": f"Method not found: {method}",
                },
            }
        )

    def serve_stdio(self, in_stream: io.TextIOBase, out_stream: io.TextIOBase) -> int:
        """Serve NDJSON lines from in_stream to out_stream (stdio pattern)."""
        count = 0
        for line in in_stream:
            if not line.strip():
                continue
            out_stream.write(self.handle_frame(line))
            out_stream.flush()
            count += 1
        return count


class MCPClient:
    """Decoupled MCP client talking strictly over an NDJSON transport seam."""

    def __init__(self, transport: Callable[[str], str]) -> None:
        self._transport = transport
        self._next_id = 1
        self._risk_cache: dict[str, RiskLevel] = {}

    def _rpc(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        req_id = self._next_id
        self._next_id += 1
        req_frame = encode_frame(
            {
                "jsonrpc": JSONRPC_VERSION,
                "id": req_id,
                "method": method,
                "params": params if params is not None else {},
            }
        )
        # Round-trip through StringIO to exercise newline-delimited stream framing.
        out_buf = io.StringIO(self._transport(req_frame))
        response = decode_frame(out_buf.readline())
        if "error" in response:
            err = response["error"]
            raise OpsAgentError(f"MCP error {err['code']}: {err['message']}")
        return response["result"]

    def initialize(self) -> dict[str, Any]:
        return self._rpc(
            "initialize",
            {"clientInfo": {"name": "ops-graph-agent", "version": "1.0.0"}},
        )

    def list_tools(self) -> list[dict[str, Any]]:
        tools = self._rpc("tools/list")["tools"]
        for tool in tools:
            risk = tool.get("annotations", {}).get("riskLevel", "destructive")
            self._risk_cache[tool["name"]] = risk
        return tools

    def risk_of(self, tool_name: str) -> RiskLevel:
        """Fail-safe risk lookup: unknown tools default to 'destructive'."""
        return self._risk_cache.get(tool_name, "destructive")

    def call_tool(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        return self._rpc("tools/call", {"name": name, "arguments": arguments})


# ---------------------------------------------------------------------------
# 3. State Snapshot, Interrupt Request & SQLite Durable Checkpoint Store
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class OpsState:
    session_id: str
    request: str
    service: str
    planned_tool: str = ""
    planned_args: dict[str, Any] = field(default_factory=dict)
    risk_level: RiskLevel = "read_only"
    approved: bool | None = None
    reviewer: str = ""
    approval_note: str = ""
    observations: tuple[str, ...] = field(default_factory=tuple)
    verified: bool = False
    attempts: int = 0
    max_attempts: int = 2
    final_summary: str = ""
    history: tuple[str, ...] = field(default_factory=tuple)

    def to_json(self) -> str:
        data = asdict(self)
        return json.dumps(data)

    @classmethod
    def from_json(cls, raw: str) -> OpsState:
        data = json.loads(raw)
        data["observations"] = tuple(data["observations"])
        data["history"] = tuple(data["history"])
        return cls(**data)


@dataclass(frozen=True)
class InterruptRequest:
    resume_token: str
    session_id: str
    tool_name: str
    arguments: dict[str, Any]
    risk_level: RiskLevel
    reason: str
    created_at: str


@dataclass(frozen=True)
class AuditRecord:
    resume_token: str
    session_id: str
    tool_name: str
    risk_level: RiskLevel
    decision: Literal["approved", "rejected"]
    reviewer: str
    note: str
    resolved_at: str


@dataclass(frozen=True)
class RunResult:
    status: RunStatus
    state: OpsState
    interrupt: InterruptRequest | None = None


class SQLiteCheckpointStore:
    """Durable SQLite persistence for checkpoints, pending approvals, and audit log."""

    def __init__(self, db_path: str = ":memory:") -> None:
        self.db_path = db_path
        self._conn = sqlite3.connect(db_path)
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        with self._conn:
            self._conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS checkpoints (
                    session_id TEXT PRIMARY KEY,
                    next_node  TEXT NOT NULL,
                    status     TEXT NOT NULL,
                    state_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS pending_approvals (
                    resume_token   TEXT PRIMARY KEY,
                    session_id     TEXT NOT NULL,
                    tool_name      TEXT NOT NULL,
                    arguments_json TEXT NOT NULL,
                    risk_level     TEXT NOT NULL,
                    reason         TEXT NOT NULL,
                    status         TEXT NOT NULL,
                    created_at     TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS approval_audit (
                    resume_token TEXT PRIMARY KEY,
                    session_id   TEXT NOT NULL,
                    tool_name    TEXT NOT NULL,
                    risk_level   TEXT NOT NULL,
                    decision     TEXT NOT NULL,
                    reviewer     TEXT NOT NULL,
                    note         TEXT NOT NULL,
                    resolved_at  TEXT NOT NULL
                );
                """
            )

    def close(self) -> None:
        self._conn.close()

    def save_checkpoint(self, session_id: str, next_node: str, status: str, state: OpsState) -> None:
        with self._conn:
            self._conn.execute(
                """
                INSERT INTO checkpoints (session_id, next_node, status, state_json, updated_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(session_id) DO UPDATE SET
                    next_node=excluded.next_node,
                    status=excluded.status,
                    state_json=excluded.state_json,
                    updated_at=excluded.updated_at
                """,
                (session_id, next_node, status, state.to_json(), _utc_now()),
            )

    def load_checkpoint(self, session_id: str) -> tuple[str, str, OpsState] | None:
        row = self._conn.execute(
            "SELECT next_node, status, state_json FROM checkpoints WHERE session_id = ?",
            (session_id,),
        ).fetchone()
        if row is None:
            return None
        return row["next_node"], row["status"], OpsState.from_json(row["state_json"])

    def save_interrupt(self, req: InterruptRequest) -> None:
        with self._conn:
            self._conn.execute(
                """
                INSERT INTO pending_approvals
                    (resume_token, session_id, tool_name, arguments_json, risk_level, reason, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, 'pending', ?)
                """,
                (
                    req.resume_token,
                    req.session_id,
                    req.tool_name,
                    json.dumps(req.arguments),
                    req.risk_level,
                    req.reason,
                    req.created_at,
                ),
            )

    def resolve_interrupt(
        self,
        resume_token: str,
        approved: bool,
        reviewer: str,
        note: str = "",
    ) -> tuple[InterruptRequest, AuditRecord]:
        existing_audit = self._conn.execute(
            "SELECT decision FROM approval_audit WHERE resume_token = ?",
            (resume_token,),
        ).fetchone()
        if existing_audit is not None:
            raise DoubleResumeError(
                f"Resume token {resume_token!r} already resolved as {existing_audit['decision']!r}"
            )

        row = self._conn.execute(
            """
            SELECT resume_token, session_id, tool_name, arguments_json, risk_level, reason, status, created_at
            FROM pending_approvals WHERE resume_token = ?
            """,
            (resume_token,),
        ).fetchone()
        if row is None:
            raise UnknownResumeTokenError(f"Unknown resume token: {resume_token!r}")

        decision: Literal["approved", "rejected"] = "approved" if approved else "rejected"
        now = _utc_now()
        req = InterruptRequest(
            resume_token=row["resume_token"],
            session_id=row["session_id"],
            tool_name=row["tool_name"],
            arguments=json.loads(row["arguments_json"]),
            risk_level=row["risk_level"],
            reason=row["reason"],
            created_at=row["created_at"],
        )
        record = AuditRecord(
            resume_token=resume_token,
            session_id=req.session_id,
            tool_name=req.tool_name,
            risk_level=req.risk_level,
            decision=decision,
            reviewer=reviewer,
            note=note,
            resolved_at=now,
        )
        with self._conn:
            self._conn.execute(
                "UPDATE pending_approvals SET status = ? WHERE resume_token = ?",
                (decision, resume_token),
            )
            self._conn.execute(
                """
                INSERT INTO approval_audit
                    (resume_token, session_id, tool_name, risk_level, decision, reviewer, note, resolved_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record.resume_token,
                    record.session_id,
                    record.tool_name,
                    record.risk_level,
                    record.decision,
                    record.reviewer,
                    record.note,
                    record.resolved_at,
                ),
            )
        return req, record

    def list_audit(self) -> list[AuditRecord]:
        rows = self._conn.execute(
            """
            SELECT resume_token, session_id, tool_name, risk_level, decision, reviewer, note, resolved_at
            FROM approval_audit ORDER BY resolved_at, resume_token
            """
        ).fetchall()
        return [AuditRecord(**dict(row)) for row in rows]


# ---------------------------------------------------------------------------
# 4. Cyclic Ops StateGraph Agent with HITL Interrupt & Checkpoint Resume
# ---------------------------------------------------------------------------


NodeFn = Callable[[OpsState], OpsState]
RouterFn = Callable[[OpsState], str]


class OpsGraphAgent:
    """Orchestrates diagnose -> plan -> (HITL gate) -> execute -> verify cycle."""

    def __init__(
        self,
        mcp_client: MCPClient,
        store: SQLiteCheckpointStore,
        planner: Callable[[OpsState], tuple[str, dict[str, Any]]] | None = None,
        verifier: Callable[[OpsState], bool] | None = None,
    ) -> None:
        self.client = mcp_client
        self.store = store
        self._planner = planner or self._default_planner
        self._verifier = verifier or self._default_verifier
        self.client.initialize()
        self.client.list_tools()

        self._nodes: dict[str, NodeFn] = {
            "diagnose": self._node_diagnose,
            "plan": self._node_plan,
            "execute_tool": self._node_execute_tool,
            "verify": self._node_verify,
            "finish": self._node_finish,
        }
        self._static_edges: dict[str, str] = {
            "diagnose": "plan",
            "execute_tool": "verify",
            "finish": END,
        }
        self._conditional_edges: dict[str, tuple[RouterFn, dict[str, str]]] = {
            "plan": (
                self._route_after_plan,
                {"execute": "execute_tool", "interrupt": "approval_gate"},
            ),
            "verify": (
                self._route_after_verify,
                {"retry": "plan", "done": "finish"},
            ),
        }

    def _default_planner(self, state: OpsState) -> tuple[str, dict[str, Any]]:
        lower = state.request.lower()
        if "deploy" in lower:
            return "deploy_prod", {"service": state.service, "version": "2.4.1"}
        if "refund" in lower:
            return "issue_refund", {"order_id": "ORD-1001", "amount_usd": 120.0}
        if "restart" in lower:
            return "restart_service", {"service": state.service, "replicas": 3}
        return "query_metrics", {"service": state.service}

    def _default_verifier(self, state: OpsState) -> bool:
        return bool(state.observations) and not state.observations[-1].startswith("ERROR:")

    def _node_diagnose(self, state: OpsState) -> OpsState:
        res = self.client.call_tool("check_service", {"service": state.service})
        obs = res["content"][0]["text"]
        return replace(state, observations=(*state.observations, f"diagnose: {obs}"))

    def _node_plan(self, state: OpsState) -> OpsState:
        tool_name, args = self._planner(state)
        risk = self.client.risk_of(tool_name)
        return replace(
            state,
            planned_tool=tool_name,
            planned_args=args,
            risk_level=risk,
            attempts=state.attempts + 1,
        )

    def _route_after_plan(self, state: OpsState) -> str:
        if state.risk_level == "read_only" or state.approved is True:
            return "execute"
        return "interrupt"

    def _node_execute_tool(self, state: OpsState) -> OpsState:
        res = self.client.call_tool(state.planned_tool, state.planned_args)
        text = res["content"][0]["text"]
        prefix = "ERROR:" if res.get("isError") else "tool:"
        return replace(
            state,
            observations=(*state.observations, f"{prefix} {text}"),
        )

    def _node_verify(self, state: OpsState) -> OpsState:
        ok = self._verifier(state)
        return replace(state, verified=ok)

    def _route_after_verify(self, state: OpsState) -> str:
        if state.verified or state.attempts >= state.max_attempts:
            return "done"
        return "retry"

    def _node_finish(self, state: OpsState) -> OpsState:
        if state.approved is False:
            summary = f"Rejected {state.planned_tool} by {state.reviewer}: {state.approval_note}"
        elif state.verified:
            summary = f"Completed {state.planned_tool} ({state.observations[-1]})"
        else:
            summary = f"Stopped after {state.attempts} attempts without full verification"
        return replace(state, final_summary=summary)

    def _run_from(self, start_node: str, state: OpsState, max_steps: int) -> RunResult:
        current = start_node
        steps = 0

        while current != END:
            if steps >= max_steps:
                raise RecursionLimitError(
                    f"Ops graph exceeded max_steps={max_steps} at node {current!r}"
                )

            if current == "approval_gate":
                token = f"tok_{uuid.uuid4().hex[:16]}"
                interrupt = InterruptRequest(
                    resume_token=token,
                    session_id=state.session_id,
                    tool_name=state.planned_tool,
                    arguments=dict(state.planned_args),
                    risk_level=state.risk_level,
                    reason=f"Tool {state.planned_tool!r} has risk_level={state.risk_level!r}",
                    created_at=_utc_now(),
                )
                state = replace(state, history=(*state.history, "approval_gate"))
                self.store.save_interrupt(interrupt)
                self.store.save_checkpoint(
                    state.session_id,
                    next_node="execute_tool",
                    status="interrupted",
                    state=state,
                )
                return RunResult(status="interrupted", state=state, interrupt=interrupt)

            state = self._nodes[current](state)
            state = replace(state, history=(*state.history, current))
            steps += 1

            if current in self._conditional_edges:
                router, path_map = self._conditional_edges[current]
                current = path_map[router(state)]
            else:
                current = self._static_edges[current]

            self.store.save_checkpoint(
                state.session_id,
                next_node=current,
                status="running" if current != END else "completed",
                state=state,
            )

        return RunResult(status="completed", state=state)

    def start(
        self,
        session_id: str,
        request: str,
        service: str,
        max_steps: int = 10,
        max_attempts: int = 2,
    ) -> RunResult:
        """Start a new ops session from the diagnose node."""
        initial = OpsState(
            session_id=session_id,
            request=request,
            service=service,
            max_attempts=max_attempts,
        )
        return self._run_from("diagnose", initial, max_steps=max_steps)

    def resume(
        self,
        resume_token: str,
        approved: bool,
        reviewer: str,
        note: str = "",
        max_steps: int = 10,
    ) -> RunResult:
        """Resolve a pending HITL interrupt and resume from its SQLite checkpoint."""
        req, _record = self.store.resolve_interrupt(
            resume_token=resume_token,
            approved=approved,
            reviewer=reviewer,
            note=note,
        )
        checkpoint = self.store.load_checkpoint(req.session_id)
        if checkpoint is None:
            raise OpsAgentError(f"Missing checkpoint for session {req.session_id!r}")
        next_node, _status, state = checkpoint
        updated_state = replace(
            state,
            approved=approved,
            reviewer=reviewer,
            approval_note=note,
        )
        start_at = next_node if approved else "finish"
        return self._run_from(start_at, updated_state, max_steps=max_steps)


def main() -> None:
    server = OpsMCPServer()
    client = MCPClient(transport=server.handle_frame)
    store = SQLiteCheckpointStore(":memory:")
    try:
        agent = OpsGraphAgent(mcp_client=client, store=store)

        print("=== Scenario 1: Read-Only Auto-Execution ===")
        res1 = agent.start("sess-ro", "Check error rate metrics", service="auth")
        print("Status: ", res1.status)
        print("Path:   ", " -> ".join(res1.state.history))
        print("Summary:", res1.state.final_summary)

        print("\n=== Scenario 2: Write Action Paused & Approved ===")
        res2 = agent.start("sess-rw", "Restart degraded service", service="payments")
        print("Status: ", res2.status)
        assert res2.interrupt is not None
        print("Paused on:", res2.interrupt.tool_name, f"({res2.interrupt.risk_level})")
        res2_done = agent.resume(
            res2.interrupt.resume_token,
            approved=True,
            reviewer="oncall_lead",
            note="Confirmed 503 spike",
        )
        print("Resumed status:", res2_done.status)
        print("Path:          ", " -> ".join(res2_done.state.history))
        print("Summary:       ", res2_done.state.final_summary)

        print("\n=== Scenario 3: Destructive Deploy Rejected ===")
        res3 = agent.start("sess-del", "Deploy new release to prod", service="payments")
        assert res3.interrupt is not None
        res3_done = agent.resume(
            res3.interrupt.resume_token,
            approved=False,
            reviewer="sre_manager",
            note="Change freeze active",
        )
        print("Status: ", res3_done.status)
        print("Summary:", res3_done.state.final_summary)
        print("Audit records:", len(store.list_audit()))
    finally:
        store.close()


if __name__ == "__main__":
    main()
