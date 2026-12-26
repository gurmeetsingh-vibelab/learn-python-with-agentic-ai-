# Lesson 72: Multi-Agent Orchestration

**Lesson Goal:** Build a Supervisor-coordinated team of narrow, least-privilege specialist agents (`DiagnosticsAgent`, `FinOpsAgent`, `VerifierAgent`) using `HandoffPacket` dataclasses, a `SpecialistAgent` `Protocol`, a pre-check `max_handoffs` loop guard, and an independent Verifier that rejects empty evidence.  
**Estimated Time:** 35–40 minutes  
**Prerequisites:** Modules 01–15 (dataclasses, `Protocol`, `Literal`, loops, guard conditions, state routing)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **Supervisor pattern** | One coordinator routes work to specialists and decides when to stop. | An ER triage nurse assigning patients to X-ray, lab, or cardiology. | `orchestrator.run("INC-101", goal)` |
| **Least-privilege specialist** | An agent given only the narrow tools needed for its single role. | A pharmacist can dispense meds but cannot perform surgery. | `permitted_tools = ("fetch_error_logs",)` |
| `HandoffPacket` | Typed dataclass carrying task goal, allowed tools, context, and evidence across hops. | A patient chart handed between doctors with test results attached. | `HandoffPacket(task_id="INC-101", ...)` |
| `SpecialistAgent` `Protocol` | Structural contract verifying any class exposes `name`, `permitted_tools`, and `run()`. | A wall socket shape—any plug that fits works without inheriting. | `isinstance(agent, SpecialistAgent)` |
| `@runtime_checkable` | Decorator allowing `isinstance(obj, MyProtocol)` checks at runtime. | Putting a go/no-go gauge on the assembly line. | `@runtime_checkable` |
| `max_handoffs` pre-check | Checking the hop counter *before* running the next specialist. | Counting elevator stops before opening the doors on another floor. | `if handoffs >= self.max_handoffs: ...` |
| **Ping-pong loop** | Two agents repeatedly handing the same task back and forth (`A -> B -> A`). | Two departments forwarding the same email forever. | `{"diagnostics": "finops", "finops": "diagnostics"}` |
| **Independent Verifier** | A separate auditor agent that validates evidence before accepting any answer. | A second engineer signing off on a flight checklist. | `verdict = self.verifier.run(verify_packet)` |
| `field(default_factory=list)` | Gives every dataclass instance its own fresh mutable list. | Handing each guest their own notebook instead of sharing one. | `evidence: list[str] = field(default_factory=list)` |

---

## Part 1: Core Python — Step by Step

### 1.1 `@dataclass` with Safe Mutable Defaults
When passing packets between agents, each packet needs its own `evidence` list and `context` dict. Using `default_factory` prevents two packets from accidentally sharing the same list:

```python
from dataclasses import dataclass, field

@dataclass
class Packet:
    task_id: str
    evidence: list[str] = field(default_factory=list)

a = Packet("T1")
b = Packet("T2")
a.evidence.append("logs:api:503")
print(a.evidence, b.evidence)
```

**Exact output:**
```text
['logs:api:503'] []
```

### 1.2 Structural Typing with `Protocol` + `@runtime_checkable`
Instead of forcing every specialist to inherit from a rigid base class, Python's `Protocol` defines *what methods and attributes an object must have*:

```python
from typing import Protocol, runtime_checkable

@runtime_checkable
class Worker(Protocol):
    name: str
    def run(self, task: str) -> str: ...

class LogWorker:
    name = "diagnostics"
    def run(self, task: str) -> str:
        return f"{self.name}:{task}"

print(isinstance(LogWorker(), Worker))
```

**Exact output:**
```text
True
```

### 1.3 Enforcing Least-Privilege Tool Intersections
Use a set lookup to ensure a specialist only ever receives tools inside its own allowlist:

```python
requested = ("fetch_error_logs", "delete_prod_db", "query_latency_metrics")
permitted = {"fetch_error_logs", "query_latency_metrics"}
allowed = tuple(t for t in requested if t in permitted)
print(allowed)
```

**Exact output:**
```text
('fetch_error_logs', 'query_latency_metrics')
```

### 1.4 Pre-Check Loop Guards
Always check the loop bound *before* invoking the next agent so you never run an extra unintended call:

```python
transitions = {"a": "b", "b": "a"}
current, visited, handoffs, max_handoffs = "a", [], 0, 3
while current is not None:
    if handoffs >= max_handoffs:
        print("halted", visited, handoffs)
        break
    visited.append(current)
    handoffs += 1
    current = transitions.get(current)
```

**Exact output:**
```text
halted ['a', 'b', 'a'] 3
```

---

## Part 2: Agentic AI Connection

Why split one "mega-agent" into a **Supervisor + Specialists + Verifier**?

1. **Smaller blast radius:** `DiagnosticsAgent` only holds `fetch_error_logs` and `query_latency_metrics`. Even if tricked, it cannot touch billing or infrastructure deletion tools.
2. **No silent ping-pong loops:** Checking `handoffs >= self.max_handoffs` *before* calling `agent.run(packet)` caps runaway `diagnostics -> finops -> diagnostics` cycles at exactly `max_handoffs` calls.
3. **No ungrounded "all clear" answers:** An independent `VerifierAgent` runs after specialist work finishes and rejects empty or malformed evidence:

```python
evidence = []
print("accepted" if evidence and all(":" in e for e in evidence) else "rejected: empty evidence")
```

**Exact output:**
```text
rejected: empty evidence
```

---

## Part 3: Line-by-Line Walkthrough of `example_72.py`

In [`example_72.py`](example_72.py):

- **Lines 17–39:** Defines `HandoffPacket` (carrying `task_id`, `goal`, `from_agent`, `to_agent`, `allowed_tools`, `context`, `evidence`, `hop_count`) and `AgentResult` (typed with `AgentStatus = Literal["ok", "handoff", "rejected", "error"]`).
- **Lines 42–49:** Declares `@runtime_checkable class SpecialistAgent(Protocol)` so any compliant class can plug straight into `SupervisorOrchestrator`.
- **Lines 52–113:** Implements `DiagnosticsAgent` (logs & latency only) and `FinOpsAgent` (cost & idle nodes only). Both include deterministic flags (`simulate_pingpong`, `simulate_empty_evidence`) to demo failure modes safely.
- **Lines 116–144:** Implements `VerifierAgent`, which independently checks that `packet.evidence` is non-empty and every item contains a `:` source separator.
- **Lines 147–228:** Implements `SupervisorOrchestrator`:
  1. `_plan_initial_route(goal)` picks `"finops"` for cost/spend goals, otherwise `"diagnostics"`.
  2. The `while True` loop runs the **pre-check guard** `if handoffs >= self.max_handoffs:` before invoking `agent.run(packet)`.
  3. Evidence is deduplicated as it accumulates across hops.
  4. When a specialist finishes (`status != "handoff"`), the Supervisor hands the collected evidence to `VerifierAgent` before returning `"verified"` or `"rejected"`.
- **Lines 231–263:** Runs four scenarios: normal diagnostics, normal FinOps, `A -> B -> A` ping-pong loop, and empty-evidence claim.

**Exact output of `python3 module_16_enterprise_agent_ops/lessons/lesson_72_multi_agent_orchestration/example_72.py`:**
```text
Protocol check: True
[INC-101] status=verified handoffs=1 route=diagnostics -> verifier
  summary: Isolated elevated 503s and p99 latency on checkout-api. | Verifier: Verified 2 evidence items.
[FIN-202] status=verified handoffs=1 route=finops -> verifier
  summary: ml-ranker spends $420/day with 2 idle GPU nodes. | Verifier: Verified 2 evidence items.
[INC-303] status=halted_max_handoffs handoffs=3 route=diagnostics -> finops -> diagnostics
  summary: Stopped after 3 handoffs (limit=3).
[INC-404] status=rejected handoffs=1 route=diagnostics -> verifier
  summary: Everything looks fine on billing-api. | Verifier: Rejected: no supporting evidence attached.
```

---

## Part 4: Common Errors & Fixes

1. **Mutable default list in a dataclass**
   ```text
   ValueError: mutable default <class 'list'> for field evidence is not allowed: use default_factory
   ```
   **Fix:** Use `evidence: list[str] = field(default_factory=list)` instead of `= []`.

2. **Calling `isinstance()` on a `Protocol` without `@runtime_checkable`**
   ```text
   TypeError: Instance and class checks can only be used with @runtime_checkable protocols
   ```
   **Fix:** Add `@runtime_checkable` right above `class SpecialistAgent(Protocol):`.

3. **Mutating a frozen dataclass**
   ```text
   dataclasses.FrozenInstanceError: cannot assign to field 'hop_count'
   ```
   **Fix:** Either keep `HandoffPacket` mutable when incrementing fields, or return a new packet via `dataclasses.replace(packet, hop_count=packet.hop_count + 1)`.

4. **Direct dict indexing on an unknown specialist name**
   ```text
   KeyError: 'finops'
   ```
   **Fix:** Use `agent = self.specialists.get(current)` and return a clean `"error"` outcome when `agent is None`.

---

## Part 5: Quick Check Quiz

1. **Why check `handoffs >= self.max_handoffs` *before* calling `agent.run(packet)`?**
   <details><summary>Answer</summary>Checking before execution guarantees you never invoke one extra specialist call past the configured limit—critical for cost and side-effect safety.</details>

2. **Why should `VerifierAgent` be separate from `DiagnosticsAgent`?**
   <details><summary>Answer</summary>An agent grading its own work tends to rubber-stamp empty or hallucinated claims. An independent Verifier enforces objective evidence rules before any answer reaches the user.</details>

3. **What happens if `HandoffPacket` uses `evidence: list[str] = []`?**
   <details><summary>Answer</summary>Python raises <code>ValueError: mutable default &lt;class 'list'&gt; for field evidence is not allowed: use default_factory</code>.</details>

4. **What advantage does `SpecialistAgent(Protocol)` have over inheritance?**
   <details><summary>Answer</summary>Any class exposing <code>name</code>, <code>permitted_tools</code>, and <code>run(packet)</code> works automatically (structural typing)—no tight coupling to a shared base class.</details>

### Mini Extension Challenge
Add a `SecurityAgent` specialist with `permitted_tools = ("scan_iam_policies",)` and update `SupervisorOrchestrator._plan_initial_route()` so goals containing `"iam"` or `"permission"` route to `"security"` first, while still requiring `VerifierAgent` approval.

---

## Run Commands

```bash
python3 module_16_enterprise_agent_ops/lessons/lesson_72_multi_agent_orchestration/example_72.py
python3 module_16_enterprise_agent_ops/lessons/lesson_72_multi_agent_orchestration/exercise_72.py
python3 module_16_enterprise_agent_ops/lessons/lesson_72_multi_agent_orchestration/solution_72.py
```
