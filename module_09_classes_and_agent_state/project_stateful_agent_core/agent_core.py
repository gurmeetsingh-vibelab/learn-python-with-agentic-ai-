# Module 09 Project: Object-Oriented Agent State & Session Manager
# Uses only Python 3.12 stdlib (classes, @property, composition, @dataclass, frozen snapshots).

from dataclasses import asdict, dataclass, field, replace
import json
from pathlib import Path
import tempfile


@dataclass(frozen=True)
class Message:
    role: str
    content: str
    tokens: int = 0


@dataclass(frozen=True)
class ToolResult:
    tool_name: str
    ok: bool
    output: str
    error: str = ""
    tokens_cost: int = 0


@dataclass(frozen=True)
class AuditEvent:
    step: int
    event_type: str
    detail: str
    ok: bool = True


@dataclass
class AgentState:
    session_id: str
    goal: str
    status: str = "running"
    messages: list[Message] = field(default_factory=list)
    results: list[ToolResult] = field(default_factory=list)
    events: list[AuditEvent] = field(default_factory=list)
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class SessionSnapshot:
    session_id: str
    goal: str
    status: str
    steps_used: int
    max_steps: int
    tokens_used: int
    token_limit: int
    messages: tuple[Message, ...] = ()
    results: tuple[ToolResult, ...] = ()
    events: tuple[AuditEvent, ...] = ()
    metadata_items: tuple[tuple[str, str], ...] = ()


class BudgetGuard:
    """Encapsulated step and token budget enforcer."""

    def __init__(self, max_steps=5, token_limit=1000, steps_used=0, tokens_used=0):
        self._max_steps = 0
        self._token_limit = 0
        self._steps_used = 0
        self._tokens_used = 0
        self.max_steps = max_steps
        self.token_limit = token_limit
        if isinstance(steps_used, bool) or not isinstance(steps_used, int) or steps_used < 0:
            raise ValueError("steps_used must be a non-negative int")
        if isinstance(tokens_used, bool) or not isinstance(tokens_used, int) or tokens_used < 0:
            raise ValueError("tokens_used must be a non-negative int")
        if steps_used > self._max_steps:
            raise ValueError("steps_used cannot exceed max_steps")
        if tokens_used > self._token_limit:
            raise ValueError("tokens_used cannot exceed token_limit")
        self._steps_used = steps_used
        self._tokens_used = tokens_used

    @property
    def max_steps(self):
        return self._max_steps

    @max_steps.setter
    def max_steps(self, value):
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError("max_steps must be a positive int")
        if value < self._steps_used:
            raise ValueError("max_steps cannot be less than steps_used")
        self._max_steps = value

    @property
    def token_limit(self):
        return self._token_limit

    @token_limit.setter
    def token_limit(self, value):
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError("token_limit must be a positive int")
        if value < self._tokens_used:
            raise ValueError("token_limit cannot be less than tokens_used")
        self._token_limit = value

    @property
    def steps_used(self):
        return self._steps_used

    @property
    def tokens_used(self):
        return self._tokens_used

    @property
    def remaining_steps(self):
        return self._max_steps - self._steps_used

    @property
    def remaining_tokens(self):
        return self._token_limit - self._tokens_used

    def consume(self, tokens=0):
        if isinstance(tokens, bool) or not isinstance(tokens, int) or tokens < 0:
            raise ValueError("tokens must be a non-negative int")
        if self._steps_used + 1 > self._max_steps:
            raise RuntimeError("step budget exhausted")
        if self._tokens_used + tokens > self._token_limit:
            raise RuntimeError("token budget exhausted")
        self._steps_used += 1
        self._tokens_used += tokens


class MemoryStore:
    """Encapsulated conversation message buffer returning safe copies."""

    def __init__(self, initial_messages=None):
        self._messages = []
        if initial_messages is not None:
            self._messages.extend(initial_messages)

    @property
    def messages(self):
        return list(self._messages)

    @property
    def count(self):
        return len(self._messages)

    @property
    def total_tokens(self):
        return sum(msg.tokens for msg in self._messages)

    def add(self, role, content, tokens=0):
        clean = content.strip()
        if not clean:
            raise ValueError("message content cannot be empty")
        if isinstance(tokens, bool) or not isinstance(tokens, int) or tokens < 0:
            raise ValueError("tokens must be a non-negative int")
        msg = Message(role=role, content=clean, tokens=tokens)
        self._messages.append(msg)
        return msg


class ToolRegistry:
    """Safe registry executing named Python tool callables."""

    def __init__(self):
        self._tools = {}

    def register(self, name, func):
        clean = name.strip()
        if not clean:
            raise ValueError("tool name cannot be empty")
        self._tools[clean] = func

    def list_tools(self):
        return sorted(self._tools.keys())

    def execute(self, name, argument, tokens_cost=0):
        if name not in self._tools:
            return ToolResult(
                tool_name=name,
                ok=False,
                output="",
                error=f"Unknown tool: {name}",
                tokens_cost=tokens_cost,
            )
        try:
            output = str(self._tools[name](argument))
            return ToolResult(
                tool_name=name,
                ok=True,
                output=output,
                error="",
                tokens_cost=tokens_cost,
            )
        except Exception as exc:
            return ToolResult(
                tool_name=name,
                ok=False,
                output="",
                error=f"{type(exc).__name__}: {exc}",
                tokens_cost=tokens_cost,
            )


class AgentSession:
    """Composed stateful agent session combining State, Budget, Memory, and Tools."""

    total_sessions_created = 0

    def __init__(self, state, budget, memory, tools):
        self.state = state
        self.budget = budget
        self.memory = memory
        self.tools = tools
        AgentSession.total_sessions_created += 1

    def record_user_prompt(self, text, tokens=0):
        if self.state.status != "running":
            raise RuntimeError(f"Cannot accept prompt when status is '{self.state.status}'")
        msg = self.memory.add("user", text, tokens=tokens)
        self.state.messages.append(msg)
        self.state.events.append(
            AuditEvent(
                step=self.budget.steps_used,
                event_type="user_prompt",
                detail=msg.content,
                ok=True,
            )
        )
        return msg

    def run_tool(self, tool_name, argument, tokens_cost=25):
        if self.state.status != "running":
            raise RuntimeError(f"Cannot run tool when status is '{self.state.status}'")

        try:
            self.budget.consume(tokens=tokens_cost)
        except RuntimeError as exc:
            self.state.status = "budget_exhausted"
            event = AuditEvent(
                step=self.budget.steps_used,
                event_type="budget_blocked",
                detail=str(exc),
                ok=False,
            )
            self.state.events.append(event)
            return ToolResult(
                tool_name=tool_name,
                ok=False,
                output="",
                error=str(exc),
                tokens_cost=0,
            )

        result = self.tools.execute(tool_name, argument, tokens_cost=tokens_cost)
        self.state.results.append(result)

        obs_text = (
            f"{tool_name}({argument}) -> {result.output}"
            if result.ok
            else f"{tool_name}({argument}) FAILED: {result.error}"
        )
        obs_msg = self.memory.add("tool", obs_text, tokens=tokens_cost)
        self.state.messages.append(obs_msg)

        self.state.events.append(
            AuditEvent(
                step=self.budget.steps_used,
                event_type="tool_call",
                detail=obs_text,
                ok=result.ok,
            )
        )
        return result

    def finish(self, summary):
        if self.state.status != "running":
            raise RuntimeError(f"Cannot finish session with status '{self.state.status}'")
        msg = self.memory.add("assistant", summary, tokens=0)
        self.state.messages.append(msg)
        self.state.status = "completed"
        self.state.events.append(
            AuditEvent(
                step=self.budget.steps_used,
                event_type="finish",
                detail=msg.content,
                ok=True,
            )
        )
        return msg

    def snapshot(self):
        return SessionSnapshot(
            session_id=self.state.session_id,
            goal=self.state.goal,
            status=self.state.status,
            steps_used=self.budget.steps_used,
            max_steps=self.budget.max_steps,
            tokens_used=self.budget.tokens_used,
            token_limit=self.budget.token_limit,
            messages=tuple(self.memory.messages),
            results=tuple(self.state.results),
            events=tuple(self.state.events),
            metadata_items=tuple(sorted(self.state.metadata.items())),
        )

    def save_snapshot(self, file_path):
        snap = self.snapshot()
        Path(file_path).write_text(snapshot_to_json(snap), encoding="utf-8")
        return snap

    def summary(self):
        return (
            f"Session {self.state.session_id} [{self.state.status}] | "
            f"steps: {self.budget.steps_used}/{self.budget.max_steps} | "
            f"tokens: {self.budget.tokens_used}/{self.budget.token_limit} | "
            f"messages: {self.memory.count} | events: {len(self.state.events)}"
        )


def snapshot_to_json(snapshot):
    """Serialize a frozen SessionSnapshot into readable JSON."""
    payload = asdict(snapshot)
    payload["metadata"] = dict(payload.pop("metadata_items"))
    return json.dumps(payload, indent=2)


def snapshot_from_json(raw_json):
    """Deserialize JSON produced by snapshot_to_json() into a SessionSnapshot."""
    data = json.loads(raw_json)
    messages = tuple(Message(**item) for item in data["messages"])
    results = tuple(ToolResult(**item) for item in data["results"])
    events = tuple(AuditEvent(**item) for item in data["events"])
    metadata_items = tuple(sorted(data["metadata"].items()))
    return SessionSnapshot(
        session_id=data["session_id"],
        goal=data["goal"],
        status=data["status"],
        steps_used=data["steps_used"],
        max_steps=data["max_steps"],
        tokens_used=data["tokens_used"],
        token_limit=data["token_limit"],
        messages=messages,
        results=results,
        events=events,
        metadata_items=metadata_items,
    )


def restore_session(snapshot, tools):
    """Rebuild a live AgentSession from an immutable SessionSnapshot."""
    state = AgentState(
        session_id=snapshot.session_id,
        goal=snapshot.goal,
        status=snapshot.status,
        messages=list(snapshot.messages),
        results=list(snapshot.results),
        events=list(snapshot.events),
        metadata=dict(snapshot.metadata_items),
    )
    budget = BudgetGuard(
        max_steps=snapshot.max_steps,
        token_limit=snapshot.token_limit,
        steps_used=snapshot.steps_used,
        tokens_used=snapshot.tokens_used,
    )
    memory = MemoryStore(initial_messages=snapshot.messages)
    return AgentSession(state=state, budget=budget, memory=memory, tools=tools)


def update_snapshot_metadata(snapshot, key, value):
    """Return a new frozen SessionSnapshot with one metadata entry updated."""
    updated = dict(snapshot.metadata_items)
    updated[key] = value
    return replace(snapshot, metadata_items=tuple(sorted(updated.items())))


def run_demo():
    """Run an offline demo saving and resuming a session via a temp directory."""
    print("=== Module 09 Project Demo: Stateful Agent Core ===")

    tools = ToolRegistry()
    tools.register("lookup_status", lambda svc: "degraded (503)" if svc == "payments" else "ok")
    tools.register("estimate_eta", lambda svc: "15m" if svc == "payments" else "0m")

    state = AgentState(
        session_id="inc-204",
        goal="Triage payments latency spike",
        metadata={"env": "prod", "team": "platform"},
    )
    budget = BudgetGuard(max_steps=4, token_limit=200)
    memory = MemoryStore()
    session = AgentSession(state=state, budget=budget, memory=memory, tools=tools)

    session.record_user_prompt("Check payments service status and ETA.", tokens=10)
    r1 = session.run_tool("lookup_status", "payments", tokens_cost=40)
    print("Tool 1 result:", r1)

    with tempfile.TemporaryDirectory() as tmp_dir:
        snap_path = Path(tmp_dir) / "inc-204.snapshot.json"
        saved = session.save_snapshot(snap_path)
        print("Before save:", session.summary())
        print("Saved snapshot file bytes:", snap_path.stat().st_size)

        loaded_snap = snapshot_from_json(snap_path.read_text(encoding="utf-8"))
        resumed = restore_session(loaded_snap, tools)
        r2 = resumed.run_tool("estimate_eta", "payments", tokens_cost=35)
        print("Resumed tool 2 result:", r2)
        resumed.finish("Payments degraded (503); recovery ETA is 15m.")
        print("After resume & finish:", resumed.summary())
        print("Original saved snapshot still running?:", saved.status == "running")
        print("Total sessions created:", AgentSession.total_sessions_created)


if __name__ == "__main__":
    run_demo()
