# Lesson 43: Encapsulation & Composition
# Assemble AgentRunner out of MemoryStore, ToolRegistry, and StepBudget.


class StepBudget:
    """Encapsulated step counter with validated @property access."""

    def __init__(self, max_steps):
        self._max_steps = 0
        self._used = 0
        self.max_steps = max_steps

    @property
    def max_steps(self):
        return self._max_steps

    @max_steps.setter
    def max_steps(self, value):
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError("max_steps must be a positive int")
        if value < self._used:
            raise ValueError("max_steps cannot be less than steps already used")
        self._max_steps = value

    @property
    def used(self):
        return self._used

    @property
    def remaining(self):
        return self._max_steps - self._used

    def consume(self, amount=1):
        if isinstance(amount, bool) or not isinstance(amount, int) or amount <= 0:
            raise ValueError("amount must be a positive int")
        if self._used + amount > self._max_steps:
            raise RuntimeError("step budget exhausted")
        self._used += amount


class MemoryStore:
    """Stores conversation messages and returns safe copies to callers."""

    def __init__(self):
        self._messages = []

    @property
    def messages(self):
        return list(self._messages)

    def add(self, role, content):
        clean_content = content.strip()
        if not clean_content:
            raise ValueError("content cannot be empty")
        self._messages.append({"role": role, "content": clean_content})

    def count(self):
        return len(self._messages)


class ToolRegistry:
    """Maps tool names to plain Python callables."""

    def __init__(self):
        self._tools = {}

    def register(self, name, func):
        self._tools[name] = func

    def list_tools(self):
        return sorted(self._tools.keys())

    def run(self, name, arg_text):
        if name not in self._tools:
            raise KeyError(f"Unknown tool: {name}")
        return self._tools[name](arg_text)


class AgentRunner:
    """Composed runner: HAS-A MemoryStore, ToolRegistry, and StepBudget."""

    def __init__(self, name, memory, tools, budget):
        self.name = name
        self.memory = memory
        self.tools = tools
        self.budget = budget

    def execute_step(self, tool_name, arg_text):
        self.budget.consume(1)
        observation = self.tools.run(tool_name, arg_text)
        self.memory.add("tool", f"{tool_name}({arg_text}) -> {observation}")
        return observation

    def report(self):
        return (
            f"{self.name} | steps: {self.budget.used}/{self.budget.max_steps} | "
            f"messages: {self.memory.count()} | tools: {self.tools.list_tools()}"
        )


def check_service(name):
    if name == "payments":
        return "degraded (503 spikes)"
    return "healthy"


def count_words(text):
    return str(len(text.split()))


def main():
    print("=== Lesson 43: Encapsulation & Composition ===")

    memory = MemoryStore()
    tools = ToolRegistry()
    tools.register("check_service", check_service)
    tools.register("count_words", count_words)
    budget = StepBudget(max_steps=2)

    runner = AgentRunner("ops-runner", memory, tools, budget)
    print("Step 1:", runner.execute_step("check_service", "payments"))
    print("Step 2:", runner.execute_step("count_words", "retry failed twice"))

    try:
        runner.execute_step("check_service", "auth")
    except RuntimeError as exc:
        print("Step 3 blocked:", exc)

    # External code cannot corrupt internal memory via the returned list copy.
    snapshot = memory.messages
    snapshot.append({"role": "attacker", "content": "injected"})
    print("Internal memory count after external append:", memory.count())

    # Setter validation protects invariants.
    try:
        budget.max_steps = 0
    except ValueError as exc:
        print("Invalid max_steps blocked:", exc)

    print(runner.report())


if __name__ == "__main__":
    main()
