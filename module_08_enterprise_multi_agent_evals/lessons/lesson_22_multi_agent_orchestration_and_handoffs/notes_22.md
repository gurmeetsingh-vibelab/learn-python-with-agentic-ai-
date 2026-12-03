# Lesson 22: Multi-Agent Orchestration & Bounded Handoffs

---

## Part 1: Core Python — Composition, Specialist Objects & Handoff Contracts

### 1.1 Composition Over Monolithic Classes
When a program handles multiple distinct responsibilities (e.g., infrastructure logs, billing checks, output verification), putting everything inside one 500-line `MegaAgent` class creates tangled bugs.

Instead, Python architecture uses **composition**:
- Build small, single-purpose **specialist classes** (`DiagnosticsAgent`, `FinOpsAgent`, `VerifierAgent`).
- Give each specialist a uniform interface (`Protocol` with `.handle(goal, shared_evidence) -> HandoffPacket`).
- Build one **Supervisor** class that stores specialists in a dictionary (`{s.name: s}`) and routes work between them!

```python
@dataclass
class HandoffPacket:
    worker: str
    summary: str
    evidence: list[str] = field(default_factory=list)
    next_worker: str | None = None
```

### 1.2 Bounded Handoff Loops (`max_handoffs`)
Whenever workers can nominate `next_worker`, two workers can accidentally bounce back and forth forever (`A -> B -> A -> B`).
A clean orchestrator enforces a hard handoff counter:
```python
handoffs = 0
while current is not None:
    if handoffs >= max_handoffs:
        return {"completed": False, "reason": "max_handoffs_exceeded"}
    handoffs += 1
    ...
```

---

## Part 2: Why This Matters in Agentic AI

Single-agent prompts degrade rapidly when overloaded:
1. **Tool confusion:** Giving one agent 25 unrelated tools (SQL, Stripe refunds, Kubernetes restarts, Slack) hurts tool-selection accuracy.
2. **Instruction dilution:** 3,000 tokens of mixed billing + SRE rules crowd out the user's actual request.
3. **Lack of checks and balances:** An agent evaluating its *own* answer often rubber-stamps mistakes!

### Enterprise Multi-Agent Patterns
- **Supervisor / Router:** Classifies the incoming request, dispatches to the narrowest specialist (`DiagnosticsAgent` or `FinOpsAgent`), and keeps each worker's context small and focused.
- **Scoped Least Privilege:** `DiagnosticsAgent` sees *only* log/metric tools; `FinOpsAgent` sees *only* billing tools.
- **Independent `VerifierAgent`:** Checks that retrieved evidence is actually non-empty and consistent *before* finalizing—a proven reliability pattern in production systems.

---

## Part 3: Walkthrough of `example_22.py`

In [example_22.py](example_22.py):
1. **Part A (`Simple Worker Composition Basics`):** Composes two tiny string worker functions stored in a dict (`upper` -> `exclaim`).
2. **Part B (`SupervisorOrchestrator`):**
   - `pick_initial_worker(goal)` routes billing/refund requests to `"finops"` and outage/ops requests to `"diagnostics"`.
   - `DiagnosticsAgent` and `FinOpsAgent` each gather domain evidence and return `next_worker="verifier"`.
   - `VerifierAgent` checks `if not shared_evidence:` (rejecting empty evidence) and sets `next_worker=None` to finish cleanly.
   - `SupervisorOrchestrator.run(...)` collects a human-readable `trace` and `evidence` list while capping handoffs at `max_handoffs=4`.

---

## Part 4: Guide for `exercise_22.py`

In [exercise_22.py](exercise_22.py), complete `SupervisorRouter`:
1. **`register(self, name, worker)`:** Store `self._workers[name] = worker`.
2. **`run(self, start_agent, task, max_handoffs=4)`:**
   - Initialize `notes: list[str] = []`, `trace: list[str] = []`, `state = {"notes": notes}`, `current = start_agent`, `handoffs = 0`.
   - Loop `while current is not None:`:
     - Check `if handoffs >= max_handoffs:` -> return `{"completed": False, "reason": "max_handoffs", "trace": trace, "notes": notes}` **before** incrementing or calling the worker!
     - Append `current` to `trace`, increment `handoffs += 1`, call `res = self._workers[current](task, state)`.
     - Append `str(res["note"])` to `notes` and set `current = res.get("next_agent")`.
   - Return `{"completed": True, "trace": trace, "notes": notes}`.

Run both files:
```bash
python module_08_enterprise_multi_agent_evals/lessons/lesson_22_multi_agent_orchestration_and_handoffs/example_22.py
python module_08_enterprise_multi_agent_evals/lessons/lesson_22_multi_agent_orchestration_and_handoffs/exercise_22.py
```

---

## Common Pitfalls

1. **Passing full raw message histories across every handoff:** Bloats context windows and leaks irrelevant noise. Pass structured `HandoffPacket` summaries + evidence instead.
2. **Checking `handoffs >= max_handoffs` *after* running the worker:** Runs one extra unbudgeted handoff (`4` instead of `3` when `max_handoffs=3`). Always check *before* invoking the worker!
3. **Using multi-agent where one clean tool call suffices:** Multi-agent adds latency; split into specialists when domains, prompts, or permissions genuinely diverge.

### Quick Check Questions
1. Why does a Supervisor + Specialist architecture outperform a single prompt with 25 tools? *(Answer: Smaller focused contexts, cleaner tool schemas, and scoped permissions per specialist.)*
2. What is the role of `VerifierAgent` in `example_22.py`? *(Answer: Independently verify that evidence was gathered before approving the final response.)*
3. Why must `SupervisorRouter.run` enforce `max_handoffs`? *(Answer: Prevents infinite ping-pong loops if two agents keep handing off to each other.)*
