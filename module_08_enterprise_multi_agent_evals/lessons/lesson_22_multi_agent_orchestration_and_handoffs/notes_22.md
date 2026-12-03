# Lesson 22: Core Python — Multi-Agent Orchestration & Bounded Handoffs

---

## Part 1: Core Python — Composition, Specialist Objects & Handoff Contracts

### Why Split One Big Class into Collaborating Specialists?
Imagine asking one employee to simultaneously be your database administrator, legal reviewer, customer support agent, and security auditor—and giving them a 50-page manual for all 4 jobs at once. They will make mistakes!

In Python architecture, this is solved through **composition** and **single-responsibility specialist classes**:
- Each specialist owns a small, focused set of tools and data (`DiagnosticsAgent`, `PolicyAgent`).
- A **Coordinator / Supervisor** holds references to those specialists and passes only a small, structured **handoff packet** (what is the sub-task? what evidence was found so far?) instead of dumping everyone's noisy internal scratchpad everywhere.

```python
@dataclass
class HandoffResult:
    agent_name: str
    summary: str
    next_agent: str | None = None
    artifacts: dict[str, object] = field(default_factory=dict)
```

### Guarding Against Agent Ping-Pong Loops
If Agent A hands off to Agent B, and Agent B hands back to Agent A, they can bounce forever unless the Supervisor enforces a **`max_handoffs` budget** and tracks visited specialists.

---

## Part 2: Why This Matters in Agentic AI

Single "do-everything" agents degrade as soon as they pass ~10–15 tools or mix unrelated instructions:
- **Context pollution:** Billing policies confuse infrastructure diagnostics.
- **Permission sprawl:** A research agent only needs *read* tools, while an execution agent holds *write* tools behind HITL approval.

### Production Multi-Agent Patterns
1. **Supervisor / Router Pattern:** A central `Supervisor` classifies the user request, delegates to `DiagnosticsAgent` or `FinOpsAgent`, passes findings to an independent `VerifierAgent`, and synthesizes the final response.
2. **Independent Verifier Agent:** Never let the same prompt that generated an action be the *only* judge of whether it met policy or citations! Separating **Generator** and **Verifier** dramatically improves reliability.

---

## Part 3: Walkthrough of `example_22.py`

In [example_22.py](example_22.py):
1. **Part A (Simple Composition Basics):** Shows two small specialist classes (`ParserWorker`, `FormatterWorker`) coordinated by a simple pipeline function.
2. **Part B (Supervisor + Specialists + Verifier):**
   - `DiagnosticsWorker` inspects infrastructure alerts; `FinOpsWorker` checks billing anomalies; `VerifierWorker` checks that evidence is non-empty before finalizing.
   - `SupervisorOrchestrator` routes requests, enforces `max_handoffs=4`, collects a structured handoff trace, and returns a final verified report.

---

## Part 4: Guide for `exercise_22.py`

Open [exercise_22.py](exercise_22.py) and implement `SupervisorRouter`:
- `register(self, name, worker)`: save worker callable in `self._workers[name]`.
- `run(self, start_agent, task, max_handoffs=4)`:
  - Loop while `current is not None`:
    - If `handoffs >= max_handoffs`: return `{"completed": False, "reason": "max_handoffs_reached", "trace": trace}`.
    - Call `result = self._workers[current](task, state)`.
    - Append `current` to `trace`, update `state` with `result["note"]`, and advance `current = result.get("next_agent")`.
  - Return `{"completed": True, "trace": trace, "notes": state["notes"]}`.

Run `example_22.py` and `exercise_22.py`:
```bash
python module_08_enterprise_multi_agent_evals/lessons/lesson_22_multi_agent_orchestration_and_handoffs/example_22.py
python module_08_enterprise_multi_agent_evals/lessons/lesson_22_multi_agent_orchestration_and_handoffs/exercise_22.py
```

---

## Common Pitfalls

1. **Passing full raw histories between every specialist:** Causes context bloat and token waste. Pass concise structured summaries (`HandoffResult`).
2. **No `max_handoffs` limit:** Two agents handing off to each other (`A -> B -> A -> B`) will spin indefinitely without a Supervisor counter.

### Quick Check Questions
1. Why does splitting tools across specialized agents outperform one giant prompt with 30 tools?
2. What is the job of an independent `VerifierAgent`?
3. How does a Supervisor prevent infinite agent-to-agent handoff loops?
