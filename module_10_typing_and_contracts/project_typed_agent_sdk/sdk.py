"""Typed Multi-Tool Agent SDK (100% Python 3.11+ stdlib).

Combines all Module 10 contracts into one cohesive SDK:
- Assignment-style type aliases (`Role`, `JsonDict`, `ToolFn`) & `str | None` / `Literal`
- `@runtime_checkable` `LLMProvider` Protocol for swappable LLM backends
- `StrEnum` action/event kinds & structured `ValidationError`
- Runtime schema validation for LLM JSON outputs AND tool arguments
- Parameterized `@registry.tool(...)` decorator with `functools.wraps`
- Retry-with-error-feedback loop & lazy step-event generator (`stream()`)
"""

from __future__ import annotations

import json
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from enum import StrEnum
from functools import wraps
from typing import Any, Literal, Protocol, TypedDict, runtime_checkable

# --- 1. Type Aliases & Message Shape (Python 3.11+ compatible) ---
Role = Literal["system", "user", "assistant", "tool"]
JsonDict = dict[str, object]
ToolFn = Callable[..., object]


class Message(TypedDict):
    role: Role
    content: str


# --- 2. Enums & Structured Errors ---
class ActionKind(StrEnum):
    TOOL_CALL = "tool_call"
    FINAL = "final"


class EventKind(StrEnum):
    START = "start"
    LLM_RETRY = "llm_retry"
    TOOL_CALL = "tool_call"
    TOOL_RESULT = "tool_result"
    FINAL = "final"
    ERROR = "error"


class ValidationError(ValueError):
    """Structured schema validation error holding every failed check."""

    def __init__(self, errors: list[str]) -> None:
        self.errors = list(errors)
        super().__init__("; ".join(self.errors))


# --- 3. Provider Protocol (Structural Subtyping) ---
@runtime_checkable
class LLMProvider(Protocol):
    """Any class exposing `model_name` and `complete(messages)` plugs into TypedAgent."""

    model_name: str

    def complete(self, messages: list[Message]) -> str:
        ...


class ScriptedLLMProvider:
    """Offline deterministic LLMProvider playing back a list of raw string replies."""

    def __init__(self, replies: list[str], model_name: str = "scripted-offline-v1") -> None:
        self.model_name = model_name
        self._replies = list(replies)
        self.calls: list[list[Message]] = []

    def complete(self, messages: list[Message]) -> str:
        self.calls.append([dict(m) for m in messages])  # snapshot history for inspection
        if not self._replies:
            raise RuntimeError("ScriptedLLMProvider ran out of scripted replies.")
        return self._replies.pop(0)


# --- 4. Validated Action, Tool Spec & Event Dataclasses ---
@dataclass(frozen=True)
class AgentAction:
    kind: ActionKind
    tool_name: str | None = None
    args: JsonDict = field(default_factory=dict)
    answer: str | None = None


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    fn: ToolFn
    required_args: tuple[str, ...] = ()
    arg_types: dict[str, type] = field(default_factory=dict)


@dataclass(frozen=True)
class AgentEvent:
    step: int
    kind: EventKind
    payload: JsonDict


@dataclass(frozen=True)
class RunResult:
    status: Literal["ok", "error"]
    answer: str | None
    steps_taken: int
    error: str | None
    events: list[AgentEvent]


# --- 5. Runtime Validators ---
def _matches_expected_type(value: object, expected: type) -> bool:
    """Strict type check that prevents bool from masquerading as int or float."""
    if expected in (int, float):
        if isinstance(value, bool):
            return False
        if expected is float:
            return isinstance(value, (int, float))
        return isinstance(value, int)
    return isinstance(value, expected)


def validate_action(raw: object) -> AgentAction:
    """Validate an untrusted decoded JSON payload into a typed AgentAction."""
    if not isinstance(raw, dict):
        raise ValidationError([f"Action must be a JSON object, got {type(raw).__name__}"])

    errors: list[str] = []
    raw_kind = raw.get("kind")
    kind: ActionKind | None = None
    try:
        if not isinstance(raw_kind, str):
            raise ValueError("kind must be a string")
        kind = ActionKind(raw_kind)
    except ValueError:
        valid = [k.value for k in ActionKind]
        errors.append(f"kind must be one of {valid}, got {raw_kind!r}")

    if kind is ActionKind.TOOL_CALL:
        tool_name = raw.get("tool_name")
        if not isinstance(tool_name, str) or not tool_name.strip():
            errors.append("tool_name must be a non-empty string for tool_call")
        args = raw.get("args", {})
        if not isinstance(args, dict):
            errors.append(f"args must be a JSON object (dict), got {type(args).__name__}")
        if errors:
            raise ValidationError(errors)
        assert isinstance(tool_name, str) and isinstance(args, dict)
        return AgentAction(kind=kind, tool_name=tool_name.strip(), args=dict(args))

    if kind is ActionKind.FINAL:
        answer = raw.get("answer")
        if not isinstance(answer, str) or not answer.strip():
            errors.append("answer must be a non-empty string for final")
        if errors:
            raise ValidationError(errors)
        assert isinstance(answer, str)
        return AgentAction(kind=kind, answer=answer.strip())

    raise ValidationError(errors or ["Invalid action payload"])


def validate_tool_args(spec: ToolSpec, args: JsonDict) -> JsonDict:
    """Check required keys and expected runtime types for a registered tool call."""
    errors: list[str] = []
    for req in spec.required_args:
        if req not in args:
            errors.append(f"Missing required argument '{req}' for tool '{spec.name}'")

    for key, value in args.items():
        expected = spec.arg_types.get(key)
        if expected is not None and not _matches_expected_type(value, expected):
            errors.append(
                f"Argument '{key}' for tool '{spec.name}' must be {expected.__name__}, "
                f"got {type(value).__name__} ({value!r})"
            )

    if errors:
        raise ValidationError(errors)
    return dict(args)


# --- 6. Parameterized @tool Decorator & Registry ---
class ToolRegistry:
    """Holds registered ToolSpecs and provides a `@registry.tool(...)` decorator."""

    def __init__(self) -> None:
        self._specs: dict[str, ToolSpec] = {}

    def tool(
        self,
        *,
        name: str,
        description: str,
        required_args: tuple[str, ...] = (),
        arg_types: dict[str, type] | None = None,
    ) -> Callable[[ToolFn], ToolFn]:
        """Decorator registering a function with schema metadata."""

        def decorator(fn: ToolFn) -> ToolFn:
            if name in self._specs:
                raise ValueError(f"Tool '{name}' is already registered")

            @wraps(fn)
            def wrapper(*args: Any, **kwargs: Any) -> object:
                return fn(*args, **kwargs)

            self._specs[name] = ToolSpec(
                name=name,
                description=description,
                fn=wrapper,
                required_args=tuple(required_args),
                arg_types=dict(arg_types or {}),
            )
            return wrapper

        return decorator

    def get(self, name: str) -> ToolSpec | None:
        return self._specs.get(name)

    def names(self) -> list[str]:
        return sorted(self._specs.keys())

    def describe_all(self) -> str:
        lines: list[str] = []
        for name in self.names():
            spec = self._specs[name]
            lines.append(f"- {name}: {spec.description} (required={list(spec.required_args)})")
        return "\n".join(lines)

    def execute(self, name: str, args: JsonDict) -> object:
        spec = self._specs.get(name)
        if spec is None:
            raise KeyError(f"Unknown tool '{name}'. Available: {self.names()}")
        validated = validate_tool_args(spec, args)
        return spec.fn(**validated)


# --- 7. Typed Multi-Tool Agent with Retry-Feedback & Lazy Event Generator ---
class TypedAgent:
    """Executes multi-step tool loops against any LLMProvider with strict runtime contracts."""

    def __init__(
        self,
        llm: LLMProvider,
        registry: ToolRegistry,
        *,
        max_steps: int = 6,
        max_retries: int = 3,
    ) -> None:
        if not isinstance(llm, LLMProvider):
            raise TypeError(f"llm must satisfy LLMProvider Protocol, got {type(llm).__name__}")
        self.llm = llm
        self.registry = registry
        self.max_steps = max_steps
        self.max_retries = max_retries

    def _system_prompt(self) -> str:
        return (
            "You are a typed tool-using agent. Respond with JSON only:\n"
            '- To call a tool: {"kind": "tool_call", "tool_name": "<name>", "args": {...}}\n'
            '- To finish: {"kind": "final", "answer": "<text>"}\n'
            f"Available tools:\n{self.registry.describe_all()}"
        )

    def stream(self, goal: str) -> Iterator[AgentEvent]:
        """Lazily yield AgentEvent items as the agent plans, retries, calls tools, and finishes."""
        messages: list[Message] = [
            {"role": "system", "content": self._system_prompt()},
            {"role": "user", "content": goal},
        ]
        yield AgentEvent(step=0, kind=EventKind.START, payload={"goal": goal, "provider": self.llm.model_name})

        for step in range(1, self.max_steps + 1):
            action: AgentAction | None = None
            last_error = "No attempts made"

            for attempt in range(1, self.max_retries + 1):
                raw_reply = self.llm.complete(messages)
                try:
                    decoded = json.loads(raw_reply)
                    action = validate_action(decoded)
                    break
                except json.JSONDecodeError as exc:
                    last_error = f"Invalid JSON: {exc.msg}"
                except ValidationError as exc:
                    last_error = f"Schema error: {exc}"

                messages.append({"role": "assistant", "content": raw_reply})
                messages.append({
                    "role": "user",
                    "content": f"Output rejected ({last_error}). Return valid JSON matching the schema.",
                })
                yield AgentEvent(
                    step=step,
                    kind=EventKind.LLM_RETRY,
                    payload={"attempt": attempt, "error": last_error},
                )

            if action is None:
                yield AgentEvent(
                    step=step,
                    kind=EventKind.ERROR,
                    payload={"error": f"Validation retries exhausted: {last_error}"},
                )
                return

            if action.kind is ActionKind.FINAL:
                yield AgentEvent(step=step, kind=EventKind.FINAL, payload={"answer": action.answer})
                return

            assert action.tool_name is not None
            yield AgentEvent(
                step=step,
                kind=EventKind.TOOL_CALL,
                payload={"tool_name": action.tool_name, "args": action.args},
            )
            try:
                tool_output = self.registry.execute(action.tool_name, action.args)
            except (KeyError, ValidationError) as exc:
                error_msg = str(exc)
                messages.append({"role": "user", "content": f"Tool error: {error_msg}. Fix arguments and retry."})
                yield AgentEvent(step=step, kind=EventKind.ERROR, payload={"error": error_msg})
                continue

            messages.append({
                "role": "tool",
                "content": json.dumps({"tool": action.tool_name, "output": tool_output}),
            })
            yield AgentEvent(
                step=step,
                kind=EventKind.TOOL_RESULT,
                payload={"tool_name": action.tool_name, "output": tool_output},
            )

        yield AgentEvent(
            step=self.max_steps,
            kind=EventKind.ERROR,
            payload={"error": f"Reached max_steps={self.max_steps} without final answer"},
        )

    def run(self, goal: str) -> RunResult:
        """Consume `stream(goal)` and return a structured RunResult summary."""
        events = list(self.stream(goal))
        last = events[-1]
        if last.kind is EventKind.FINAL:
            return RunResult(
                status="ok",
                answer=str(last.payload["answer"]),
                steps_taken=last.step,
                error=None,
                events=events,
            )
        return RunResult(
            status="error",
            answer=None,
            steps_taken=last.step,
            error=str(last.payload.get("error", "Unknown error")),
            events=events,
        )


def build_demo_registry() -> ToolRegistry:
    """Create a sample registry with typed math and SLA lookup tools."""
    registry = ToolRegistry()

    @registry.tool(
        name="multiply",
        description="Multiply two numbers.",
        required_args=("a", "b"),
        arg_types={"a": float, "b": float},
    )
    def multiply(a: float, b: float) -> float:
        return round(a * b, 4)

    @registry.tool(
        name="lookup_sla",
        description="Look up monthly uptime target for a service tier.",
        required_args=("tier",),
        arg_types={"tier": str},
    )
    def lookup_sla(tier: str) -> dict[str, object]:
        table = {"starter": 99.0, "pro": 99.9, "enterprise": 99.99}
        uptime = table.get(tier.lower())
        if uptime is None:
            return {"found": False, "tier": tier}
        return {"found": True, "tier": tier.lower(), "uptime_pct": uptime}

    return registry


def main() -> None:
    print("=== Project: Typed Multi-Tool Agent SDK ===")
    registry = build_demo_registry()
    provider = ScriptedLLMProvider([
        "{broken json on purpose",
        json.dumps({"kind": "tool_call", "tool_name": "lookup_sla", "args": {"tier": "pro"}}),
        json.dumps({"kind": "tool_call", "tool_name": "multiply", "args": {"a": 43200, "b": 0.001}}),
        json.dumps({"kind": "final", "answer": "Pro tier (99.9% SLA) allows 43.2 downtime minutes/month."}),
    ])
    agent = TypedAgent(llm=provider, registry=registry, max_steps=5, max_retries=3)

    events = agent.stream("Calculate allowed monthly downtime for the pro tier.")
    print("First lazy event:", next(events))
    for ev in events:
        print(f"  step={ev.step} kind={ev.kind.value:11s} payload={ev.payload}")


if __name__ == "__main__":
    main()
