# Lesson 42: Classes, Objects, __init__ & self
# Build independent agent sessions with a shared class-level counter.


class AgentSession:
    """Tracks step and token usage for a single agent run."""

    default_max_steps = 5
    total_sessions_created = 0

    def __init__(self, agent_name, max_steps=None):
        self.agent_name = agent_name
        if max_steps is None:
            self.max_steps = AgentSession.default_max_steps
        else:
            self.max_steps = max_steps
        self.steps_used = 0
        self.tokens_used = 0
        self.active = True
        AgentSession.total_sessions_created += 1

    def remaining_steps(self):
        return self.max_steps - self.steps_used

    def record_step(self, tokens):
        if not self.active:
            print(f"[{self.agent_name}] Ignored step: session is closed.")
            return False
        if self.steps_used >= self.max_steps:
            print(f"[{self.agent_name}] Blocked step: max_steps ({self.max_steps}) reached.")
            return False
        self.steps_used += 1
        self.tokens_used += tokens
        return True

    def close(self):
        self.active = False

    def summary(self):
        state = "active" if self.active else "closed"
        return (
            f"{self.agent_name} ({state}) | "
            f"steps: {self.steps_used}/{self.max_steps} | "
            f"tokens: {self.tokens_used}"
        )


def main():
    print("=== Lesson 42: Agent Sessions & Budget Counters ===")

    triage = AgentSession("triage-bot")
    billing = AgentSession("billing-bot", max_steps=3)

    triage.record_step(120)
    triage.record_step(95)
    billing.record_step(80)
    billing.close()
    billing.record_step(50)

    print(triage.summary())
    print(billing.summary())
    print("Triage remaining steps:", triage.remaining_steps())
    print("Billing remaining steps:", billing.remaining_steps())
    print("Total sessions created:", AgentSession.total_sessions_created)

    # Assigning a class attribute name on an instance only shadows it on THAT instance.
    triage.default_max_steps = 99
    print("Class default_max_steps:", AgentSession.default_max_steps)
    print("Triage default_max_steps:", triage.default_max_steps)
    print("Billing default_max_steps:", billing.default_max_steps)


if __name__ == "__main__":
    main()
