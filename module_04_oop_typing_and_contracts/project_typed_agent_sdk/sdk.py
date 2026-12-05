"""Module 04 Project: Typed Multi-Tool Agent SDK with Swappable Providers & Schema Validation.

WHAT WE ARE BUILDING:
A clean, production-style Python Agent SDK combining all three lessons of Module 04:
1. `@dataclass` domain models (`Message`, `ToolSpec`, `AgentState`, `AgentReport`).
2. `LLMProvider(Protocol)` + dependency injection so `ScriptedLLMProvider` and
   `HeuristicLLMProvider` swap without changing `TypedAgent`.
3. Runtime JSON schema validation (`parse_and_validate_action`) + tool/argument checks
   that feed structured error observations back into `AgentState.messages` for self-correction.
"""

import json
from dataclasses import dataclass, field
from typing import Callable, Literal, Protocol


@dataclass
class Message:
    """One typed conversation turn inside an agent's message history."""

    # `Literal[...]` documents the 4 valid chat roles for static type checkers.
    role: Literal["system", "user", "assistant", "tool"]
    content: str


@dataclass
class ToolSpec:
    """Declarative contract for one tool that `TypedAgent` can invoke."""

    name: str
    description: str
    # `tuple[str, ...]` = variable-length immutable tuple of required argument names.
    required_args: tuple[str, ...]
    # `Callable[[dict[str, object]], str]` = function taking an args dict and returning str.
    handler: Callable[[dict[str, object]], str]


@dataclass
class AgentState:
    """Mutable per-run state tracking goal, step budget, messages, and tool history."""

    goal: str
    max_steps: int = 5
    steps: int = 0
    # `field(default_factory=list)` ensures every `AgentState` gets its own fresh lists.
    messages: list[Message] = field(default_factory=list)
    tool_history: list[str] = field(default_factory=list)


@dataclass
class AgentReport:
    """Final structured outcome returned by `TypedAgent.run()`."""

    final_answer: str
    steps_used: int
    completed: bool
    tool_history: list[str]


class LLMProvider(Protocol):
    """Structural contract for any LLM backend used by `TypedAgent`."""

    # `...` (Ellipsis) marks a signature-only stub; concrete providers need not subclass this.
    def complete(self, messages: list[Message]) -> str: ...


class ScriptedLLMProvider:
    """Deterministic scripted provider for demos and unit testing."""

    def __init__(self, responses: list[str]) -> None:
        # Defensive copy (`list(responses)`) so `.pop(0)` never mutates the caller's list.
        self._responses = list(responses)

    def complete(self, messages: list[Message]) -> str:
        """Return the next scripted JSON string, or a safe final fallback when empty."""
        if not self._responses:
            return json.dumps({"type": "final", "answer": "No scripted responses remaining."})
        return self._responses.pop(0)


class HeuristicLLMProvider:
    """Local rule-based provider demonstrating provider swappability without API keys."""

    def complete(self, messages: list[Message]) -> str:
        """Call `check_service` if no tool observation exists yet; otherwise finish."""
        tool_msgs = [m for m in messages if m.role == "tool"]
        if not tool_msgs:
            return json.dumps(
                {"type": "tool_call", "tool": "check_service", "args": {"service": "checkout"}}
            )
        return json.dumps({"type": "final", "answer": f"Resolved using evidence: {tool_msgs[-1].content}"})


def parse_and_validate_action(raw_json: str) -> tuple[str, dict[str, object]]:
    """Validate LLM JSON payload against the SDK's strict action contract."""
    # `json.loads` raises `json.JSONDecodeError` if `raw_json` is not valid JSON syntax.
    data = json.loads(raw_json)
    if not isinstance(data, dict):
        raise ValueError("Response must be a JSON object")

    action_type = data.get("type")
    if action_type == "final":
        answer = data.get("answer")
        # `.strip()` rejects whitespace-only strings like `"   "`.
        if not isinstance(answer, str) or not answer.strip():
            raise ValueError("'final' action requires a non-empty string 'answer'")
        return ("final", {"answer": answer.strip()})

    if action_type == "tool_call":
        tool = data.get("tool")
        args = data.get("args")
        if not isinstance(tool, str) or not tool.strip():
            raise ValueError("'tool_call' requires a non-empty string 'tool'")
        if not isinstance(args, dict):
            raise ValueError("'tool_call' requires a dictionary 'args'")
        return ("tool_call", {"tool": tool.strip(), "args": args})

    raise ValueError("Field 'type' must be 'tool_call' or 'final'")


class TypedAgent:
    """Clean, extensible agent runtime using dataclasses, Protocols, and typed tools."""

    def __init__(self, llm: LLMProvider, tools: list[ToolSpec], system_prompt: str) -> None:
        # Dependency injection: `llm` and `tools` are passed in, never hardcoded.
        self._llm = llm
        # Dict comprehension indexes tools by name for O(1) lookup during the loop.
        self._tools: dict[str, ToolSpec] = {t.name: t for t in tools}
        self._system_prompt = system_prompt

    def run(self, goal: str, max_steps: int = 5) -> AgentReport:
        """Execute the bounded Think-Validate-Act loop until `"final"` or `max_steps`."""
        state = AgentState(goal=goal, max_steps=max_steps)
        state.messages.append(Message(role="system", content=self._system_prompt))
        state.messages.append(Message(role="user", content=goal))

        while state.steps < state.max_steps:
            state.steps += 1
            raw_reply = self._llm.complete(state.messages)

            try:
                action_type, payload = parse_and_validate_action(raw_reply)
            except (json.JSONDecodeError, ValueError) as exc:
                # Feed schema validation errors back to the LLM so it can self-correct.
                state.messages.append(
                    Message(role="tool", content=f"SCHEMA_ERROR: {exc}. Please return valid JSON.")
                )
                continue

            if action_type == "final":
                return AgentReport(
                    final_answer=str(payload["answer"]),
                    steps_used=state.steps,
                    completed=True,
                    tool_history=list(state.tool_history),
                )

            tool_name = str(payload["tool"])
            args = payload["args"]
            assert isinstance(args, dict)

            spec = self._tools.get(tool_name)
            if spec is None:
                state.messages.append(
                    Message(role="tool", content=f"TOOL_ERROR: Unknown tool '{tool_name}'.")
                )
                continue

            missing = [req for req in spec.required_args if req not in args]
            if missing:
                state.messages.append(
                    Message(role="tool", content=f"ARGS_ERROR: Missing required args {missing} for '{tool_name}'.")
                )
                continue

            output = spec.handler(args)
            state.tool_history.append(tool_name)
            state.messages.append(Message(role="tool", content=output))

        return AgentReport(
            final_answer="Stopped: max_steps reached without final answer.",
            steps_used=state.steps,
            completed=False,
            tool_history=list(state.tool_history),
        )


def build_default_tools() -> list[ToolSpec]:
    """Build the default microservice-check toolset for demos and tests."""

    def check_service(args: dict[str, object]) -> str:
        svc = str(args["service"])
        return f"Service '{svc}' is healthy (p95=45ms)."

    return [
        ToolSpec(
            name="check_service",
            description="Check latency and health for a microservice.",
            required_args=("service",),
            handler=check_service,
        )
    ]


def main() -> None:
    tools = build_default_tools()

    print("=== DEMO 1: SELF-CORRECTING SCRIPTED PROVIDER ===")
    scripted = ScriptedLLMProvider([
        "{bad json",
        json.dumps({"type": "tool_call", "tool": "check_service", "args": {"service": "billing"}}),
        json.dumps({"type": "final", "answer": "Billing service verified healthy."}),
    ])
    report1 = TypedAgent(scripted, tools, "Be accurate.").run("Check billing", max_steps=5)
    print(report1, "\n")

    print("=== DEMO 2: SWAPPED HEURISTIC PROVIDER ===")
    report2 = TypedAgent(HeuristicLLMProvider(), tools, "Be concise.").run("Check checkout", max_steps=4)
    print(report2)


if __name__ == "__main__":
    main()
