# Lesson 44: @dataclass & default_factory
# Model structured agent records with Message, ToolResult, and AgentState.

from dataclasses import dataclass, field


@dataclass
class Message:
    role: str
    content: str
    tokens: int = 0


@dataclass
class ToolResult:
    tool_name: str
    ok: bool
    output: str
    error: str = ""


@dataclass
class AgentState:
    session_id: str
    goal: str
    step: int = 0
    max_steps: int = 5
    status: str = "running"
    messages: list[Message] = field(default_factory=list)
    results: list[ToolResult] = field(default_factory=list)
    metadata: dict[str, str] = field(default_factory=dict)

    def add_message(self, role, content, tokens=0):
        self.messages.append(Message(role=role, content=content, tokens=tokens))

    def record_result(self, result):
        self.step += 1
        self.results.append(result)


def main():
    print("=== Lesson 44: Dataclasses & default_factory ===")

    # 1. Auto __init__, __repr__, and value-based __eq__
    m1 = Message("user", "Check API latency", tokens=12)
    m2 = Message("user", "Check API latency", tokens=12)
    print("Message repr:", repr(m1))
    print("m1 == m2:", m1 == m2)
    print("m1 is m2:", m1 is m2)

    # 2. Nested dataclasses with independent mutable defaults
    state_a = AgentState(session_id="sess-01", goal="Investigate 503 errors")
    state_b = AgentState(session_id="sess-02", goal="Audit billing retries")

    state_a.add_message("user", "Check payments service", tokens=10)
    state_a.record_result(ToolResult("check_service", True, "503 spike detected"))
    state_a.metadata["env"] = "prod"

    print("state_a:", state_a)
    print("state_b messages count:", len(state_b.messages))
    print("state_b metadata:", state_b.metadata)
    print("Separate message lists?:", state_a.messages is not state_b.messages)


if __name__ == "__main__":
    main()
