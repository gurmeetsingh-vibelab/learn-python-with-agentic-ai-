# Lesson 22: Multi-Agent Orchestration & Bounded Handoffs

---

## Glossary: Key Terms Used in This Lesson (With Explanations & Examples)

| Term | Plain-English Explanation | Concrete Example |
| :--- | :--- | :--- |
| **Composition** | Building a coordinator out of smaller, focused helper objects stored as attributes rather than cramming all logic into one huge class or inheritance hierarchy. | `self._workers = {s.name: s for s in specialists}` |
| **`Protocol`** | A `typing` contract defining what attributes and methods an object must have—any matching class qualifies automatically without inheriting from it (structural subtyping). | `class SpecialistAgent(Protocol): name: str` |
| **`...` (`Ellipsis`)** | Placeholder body used in a `Protocol` method signature to declare parameter and return types without writing an implementation. | `def handle(self, goal: str, ...) -> HandoffPacket: ...` |
| **`@dataclass` & `field(default_factory=list)`** | Class decorator generating `__init__`/`__repr__`; `default_factory=list` gives every new instance its own fresh empty list instead of sharing one mutable list. | `evidence: list[str] = field(default_factory=list)` |
| **`HandoffPacket`** | A structured dataclass carrying a worker's `summary`, gathered `evidence`, and `next_worker` target between agents instead of dumping raw chat logs. | `HandoffPacket(worker="finops", summary="...", next_worker="verifier")` |
| **Union Type (`str \| None`)** | Type hint meaning a value can be either a `str` (a worker name) or `None` (no next worker—stop the loop). | `next_worker: str \| None = None` |
| **`Callable[[A, B], R]`** | Type hint describing a function that accepts positional arguments of types `A`, `B` and returns type `R`; often stored in a readable type alias. | `WorkerFn = Callable[[str, dict[str, object]], dict[str, object]]` |
| **Dict Comprehension** | One-line expression that builds a dictionary by looping over an iterable (`{key: value for item in items}`). | `{s.name: s for s in specialists}` |
| **`list.extend()` vs. `.append()`** | `.append(x)` adds `x` as a single item; `.extend(xs)` unpacks every element from `xs` into the target list. | `evidence.extend(["item1", "item2"])` |
| **`is not None`** | Identity check testing whether a variable holds an actual value rather than the singleton `None` sentinel. | `while current is not None:` |
| **`max_handoffs` Loop Guard** | A hard counter checked *before* each worker runs so two agents bouncing back and forth (`A -> B -> A`) cannot loop forever. | `if handoffs >= max_handoffs: return {"completed": False, ...}` |
| **`lambda` Function** | An inline, anonymous single-expression function useful for small transformations or quick test stubs. | `lambda s: s.upper()` |
| **Supervisor Pattern** | Architecture where one router classifies a request, delegates to a narrow specialist, and tracks handoffs until completion. | `SupervisorOrchestrator.pick_initial_worker(goal)` |
| **Independent Verifier** | A separate agent that inspects gathered evidence before final approval so the worker that produced an answer does not grade itself. | `VerifierAgent.handle(...)` |

---

## Part 1: Core Python — Every Concept & Syntax Used in Lesson 22

### 1.1 Composition Over Monolithic Classes (and `lambda` Pipelines)
When one system handles infrastructure diagnostics, billing audits, and quality verification, cramming everything into a single 500-line `MegaAgent` class creates tangled state and fragile conditionals. **Composition** solves this by assembling small, single-purpose objects inside a coordinator:
- Each specialist owns one narrow responsibility (`DiagnosticsAgent`, `FinOpsAgent`, `VerifierAgent`).
- The coordinator (`SupervisorOrchestrator`) holds references to those objects in a dictionary (`self._workers`) instead of inheriting from them.

You can see the same idea at tiny scale with functions in Part A of `example_22.py`:
```python
sample_workers = {
    "upper": lambda s: s.upper(),      # Anonymous function taking `s`, returning uppercase string
    "exclaim": lambda s: s + "!",      # Anonymous function taking `s`, appending "!"
}
val = sample_workers["exclaim"](sample_workers["upper"]("multi agent"))
# Step 1: sample_workers["upper"]("multi agent") -> "MULTI AGENT"
# Step 2: sample_workers["exclaim"]("MULTI AGENT") -> "MULTI AGENT!"
```
Here, `"upper"` and `"exclaim"` are stored by name in a `dict` and composed cleanly (`f(g(x))`) without a single `if/elif` branch.

### 1.2 `@dataclass`, `field(default_factory=list)`, and Union Types (`str | None`)
Look closely at `HandoffPacket` in `example_22.py`:
```python
from dataclasses import dataclass, field

@dataclass
class HandoffPacket:
    worker: str
    summary: str
    evidence: list[str] = field(default_factory=list)
    next_worker: str | None = None
```
Every line teaches an important Python rule:
1. **`@dataclass`**: Automatically writes `__init__`, `__repr__`, and `__eq__` from the typed fields so you don't write boilerplate constructors.
2. **Why `field(default_factory=list)` instead of `= []`?** In Python, default argument values are evaluated once when the class is defined. If two `HandoffPacket` instances shared one default `[]`, appending evidence to packet A would silently mutate packet B! Python's `@dataclass` actually raises a `ValueError` if you try `evidence: list[str] = []`. Passing `field(default_factory=list)` tells Python to call `list()` fresh for every new packet.
3. **`str | None = None`**: The `|` ("union") operator (Python 3.10+) declares that `next_worker` may hold either a `str` (like `"verifier"`) or `None` (meaning "no further handoff—we are done"), defaulting to `None` when omitted.

### 1.3 `typing.Protocol` and Structural Subtyping (`...`)
In `example_22.py`, `DiagnosticsAgent`, `FinOpsAgent`, and `VerifierAgent` do **not** inherit from a parent class (`class DiagnosticsAgent(BaseAgent):`). Instead, we define a `Protocol`:
```python
from typing import Protocol

class SpecialistAgent(Protocol):
    name: str

    def handle(self, goal: str, shared_evidence: list[str]) -> HandoffPacket: ...
```
- **`Protocol`** enables **structural subtyping** (type-checked duck typing): *any* class that defines a `name: str` attribute and a `.handle(self, goal: str, shared_evidence: list[str]) -> HandoffPacket` method satisfies `SpecialistAgent`.
- **`...` (`Ellipsis`)**: In a `Protocol` method, `...` replaces the function body (just like `pass` in abstract stubs) to tell readers and type checkers "implementations live on concrete classes, not here."
- **Class Attribute (`name = "diagnostics"`)**: Defined directly on the class body, readable via `self.name` on an instance or `s.name` inside the supervisor's dictionary comprehension.

### 1.4 Type Aliases & `Callable` Signatures (`exercise_22.py`)
In `exercise_22.py`, specialists are lightweight functions rather than classes. Look at line 17:
```python
from typing import Callable

WorkerFn = Callable[[str, dict[str, object]], dict[str, object]]
```
How to read `Callable[[Arg1, Arg2], ReturnType]`:
- **Outer brackets `[..., ...]`**: Separate parameter types (left) from the return type (right).
- **Inner brackets `[str, dict[str, object]]`**: Means the function takes **two** positional arguments: a `str` (`task`) and a `dict[str, object]` (`state`, whose keys are strings and values can be any Python `object`, such as a `list[str]`).
- **Return type `dict[str, object]`**: Means the function returns a dictionary with string keys (`"note"`, `"next_agent"`).
- **`WorkerFn = ...`**: Creates a **type alias** so methods like `def register(self, name: str, worker: WorkerFn) -> None:` stay short and readable (`-> None` signals the method mutates `self._workers` and returns nothing).

### 1.5 Dict Comprehensions, `_private` Attributes, `.extend()`, `.get()`, and `is not None`
Inside `SupervisorOrchestrator` (`example_22.py`):
- **`self._workers = {s.name: s for s in specialists}`**:
  - A **dict comprehension** builds `{"diagnostics": DiagnosticsAgent(), "finops": FinOpsAgent(), "verifier": VerifierAgent()}` in one pass.
  - The leading underscore in **`_workers`** is Python's convention for "internal attribute—use `.run(...)` or `.register(...)` instead of poking at this dict directly."
- **`while current is not None:`**:
  - Always check for `None` with `is None` or `is not None` (identity comparison against the single `None` object), never `== None` or `while current:` (because an accidental empty string `""` would also be falsy and silently exit instead of raising a `KeyError` on an invalid name!).
- **`if not shared_evidence:`**:
  - In `VerifierAgent`, an empty list `[]` is falsy, so `not shared_evidence` cleanly detects zero evidence items.
- **`evidence.extend(packet.evidence)` vs. `evidence.append(packet.evidence)`**:
  - If `evidence` is `["a"]` and `packet.evidence` is `["b", "c"]`:
    - `evidence.extend(packet.evidence)` produces `["a", "b", "c"]` (flat list of strings).
    - `evidence.append(packet.evidence)` would produce `["a", ["b", "c"]]` (broken nested list!).
- **`res.get("next_agent")` (`exercise_22.py`)**:
  - Safely fetches `"next_agent"`, returning `None` if a worker omits the key instead of crashing with `KeyError`.

### 1.6 Bounded `while` Loops & Pre-Check Handoff Guards (`max_handoffs`)
Whenever workers nominate the next worker, two bugs can happen in production:
1. A cyclic loop (`"a" -> "b" -> "a" -> "b" ...`).
2. Checking the budget *after* invoking the worker, which executes `max_handoffs + 1` steps!

Trace the exact order in `SupervisorOrchestrator.run`:
```python
handoffs = 0
while current is not None:
    if handoffs >= max_handoffs:          # 1. Check BEFORE running the next worker!
        return {"completed": False, "reason": "max_handoffs_exceeded", "trace": trace}
    handoffs += 1                         # 2. Consume 1 budget slot
    worker = self._workers[current]
    packet = worker.handle(goal, evidence)
    ...
    current = packet.next_worker
```
With `max_handoffs=3` on a ping-pong loop (`a -> b -> a -> ...`):
- Iteration 1: `handoffs` is `0 < 3` -> runs `"a"`, `handoffs` becomes `1`, `trace = ["a"]`.
- Iteration 2: `handoffs` is `1 < 3` -> runs `"b"`, `handoffs` becomes `2`, `trace = ["a", "b"]`.
- Iteration 3: `handoffs` is `2 < 3` -> runs `"a"`, `handoffs` becomes `3`, `trace = ["a", "b", "a"]`.
- Iteration 4: `handoffs` is `3 >= 3` -> stops **before** running `"b"` a second time! Exact budget enforced: 3 workers ran, never 4.

### 1.7 Shared Mutable `state` Aliasing & `if __name__ == "__main__":`
In `exercise_22.py`, notice the hint:
```python
notes: list[str] = []
state: dict[str, object] = {"notes": notes}
```
Because Python stores **references** to objects, `state["notes"]` points to the exact same list object as `notes`. When `run()` appends `str(res["note"])` to `notes`, any worker inspecting `state["notes"]` immediately sees every note recorded so far.

Finally, `if __name__ == "__main__": main()` ensures the demo or self-checks run only when the file is executed directly from the command line, not when another script imports `SupervisorOrchestrator` or `SupervisorRouter`.

---

## Part 2: Agentic AI Concepts Explained Simply

### 2.1 Why Single-Agent Prompts Degrade at Scale
Putting every tool and every business rule into one giant LLM prompt breaks down quickly in real applications:
1. **Tool Confusion:** Giving one model 25 unrelated tools (SQL queries, Kubernetes restarts, Stripe refunds, Slack posts) increases wrong tool selection and malformed arguments.
2. **Instruction Dilution:** Thousands of tokens of mixed SRE runbooks and finance policies compete for attention, causing the model to overlook critical constraints.
3. **Self-Grading Blindness:** Asking the same agent *"Did you answer accurately?"* often produces rubber-stamped approvals for its own hallucinations.

### 2.2 Supervisor + Specialists + Independent Verifier
Enterprise multi-agent systems split work along clean boundaries:
- **Supervisor / Router (`SupervisorOrchestrator`):** Classifies intent (`pick_initial_worker`), dispatches to the narrowest specialist, passes shared evidence forward, and enforces the `max_handoffs` budget.
- **Scoped Least Privilege:** `DiagnosticsAgent` only receives log/metric tools; `FinOpsAgent` only receives billing tools. Even if a diagnostics flow goes sideways, it cannot accidentally issue a Stripe refund.
- **Structured Handoff Contracts (`HandoffPacket`):** Instead of forwarding an entire 40-turn raw conversation transcript between workers (which bloats token cost and leaks noisy distractions), each specialist returns a compact `HandoffPacket` containing `summary`, `evidence`, and `next_worker`.
- **Independent Verifier (`VerifierAgent`):** Acts as a mandatory quality gate before returning to the user. In `example_22.py`, both `DiagnosticsAgent` and `FinOpsAgent` route to `"verifier"`, which rejects empty evidence and only clears the run when concrete findings exist.

---

## Part 3: Line-by-Line Walkthrough of `example_22.py`

Open [example_22.py](example_22.py) and follow along line by line:

1. **Lines 14–15 (`Imports`):** Imports `dataclass` and `field` for structured packets, plus `Protocol` for structural typing.
2. **Lines 18–30 (`HandoffPacket`):** Defines the inter-agent contract with `worker`, `summary`, `evidence` (using `field(default_factory=list)` for per-instance safety), and `next_worker: str | None = None`.
3. **Lines 32–41 (`SpecialistAgent` Protocol):** Declares that any specialist must expose `name: str` and `.handle(goal, shared_evidence) -> HandoffPacket`.
4. **Lines 44–56 (`DiagnosticsAgent`):** Sets `name = "diagnostics"`, simulates finding a 503 error spike, and returns a `HandoffPacket` routing `next_worker="verifier"`.
5. **Lines 59–71 (`FinOpsAgent`):** Sets `name = "finops"`, simulates confirming a duplicate `$49.00` charge, and also hands off to `next_worker="verifier"`.
6. **Lines 74–91 (`VerifierAgent`):** Checks `if not shared_evidence:` to reject unverified claims; otherwise returns `"VERIFIED ..."` with `next_worker=None` to end the loop.
7. **Lines 94–100 (`SupervisorOrchestrator.__init__`):** Receives `specialists: list[SpecialistAgent]` and builds `self._workers = {s.name: s for s in specialists}` via dict comprehension.
8. **Lines 102–107 (`pick_initial_worker`):** Lowercases `goal` and routes billing keywords (`"invoice"`, `"refund"`, `"charge"`) to `"finops"`, defaulting everything else to `"diagnostics"`.
9. **Lines 109–129 (`run`):** Initializes `current`, `evidence`, `trace`, and `handoffs = 0`. Loops `while current is not None:`, enforces `if handoffs >= max_handoffs:` *before* invoking `self._workers[current].handle(...)`, logs `trace`, extends `evidence`, and advances `current = packet.next_worker`.
10. **Lines 132–159 (`main` & Entry Guard):**
    - **Part A (Lines 136–140):** Demonstrates composing two `lambda` workers (`"upper"` then `"exclaim"`) stored in a dict.
    - **Part B (Lines 145–155):** Instantiates `SupervisorOrchestrator([DiagnosticsAgent(), FinOpsAgent(), VerifierAgent()])` and runs both an outage request and a billing request, printing `completed` and `trace`.

---

## Part 4: Step-by-Step Guide for `exercise_22.py`

Open [exercise_22.py](exercise_22.py) and complete `SupervisorRouter`:

### Task 1: `register(self, name: str, worker: WorkerFn) -> None`
- Store the worker callable in the internal dictionary:
  ```python
  self._workers[name] = worker
  ```

### Task 2: `run(self, start_agent: str, task: str, max_handoffs: int = 4) -> dict[str, object]`
1. Initialize your tracking variables:
   - `notes: list[str] = []`
   - `trace: list[str] = []`
   - `state: dict[str, object] = {"notes": notes}`
   - `current: str | None = start_agent`
   - `handoffs = 0`
2. Loop `while current is not None:`:
   - **Budget guard first:** `if handoffs >= max_handoffs:` return `{"completed": False, "reason": "max_handoffs", "trace": trace, "notes": notes}`.
   - Increment `handoffs += 1` and record `trace.append(current)`.
   - Invoke `res = self._workers[current](task, state)`.
   - Append `str(res["note"])` to `notes`.
   - Advance `next_val = res.get("next_agent")` and set `current = str(next_val) if next_val is not None else None` (converting cleanly so type checkers stay happy with `dict[str, object]`).
3. After the loop exits normally (`current is None`), return `{"completed": True, "trace": trace, "notes": notes}`.

Run both files to verify:
```bash
python module_08_enterprise_multi_agent_evals/lessons/lesson_22_multi_agent_orchestration_and_handoffs/example_22.py
python module_08_enterprise_multi_agent_evals/lessons/lesson_22_multi_agent_orchestration_and_handoffs/exercise_22.py
```

---

## Common Pitfalls

1. **Checking `handoffs >= max_handoffs` *after* running the worker:** Causes an off-by-one bug where `max_handoffs=3` lets 4 workers execute before stopping! Always check *before* calling `self._workers[current]`.
2. **Writing `evidence: list[str] = []` on a `@dataclass`:** Raises `ValueError: mutable default <class 'list'> for field evidence is not allowed`. Always use `field(default_factory=list)`.
3. **Using `evidence.append(packet.evidence)` instead of `evidence.extend(packet.evidence)`:** Creates nested lists (`[["finding1"]]`) instead of a flat `list[str]`.
4. **Dumping raw full conversation histories across every handoff:** Bloats context windows and confuses downstream specialists. Pass structured `HandoffPacket` summaries and evidence instead.
5. **Over-splitting trivial tasks into multiple agents:** Multi-agent handoffs add latency and token cost; use a single agent with clean tools unless domains, prompts, or permissions genuinely diverge.

### Quick Check Questions
1. Why does `HandoffPacket` use `field(default_factory=list)` instead of `= []`? *(Answer: So each packet instance receives its own independent empty list rather than sharing one mutable list across instances.)*
2. How does `SpecialistAgent(Protocol)` work without `DiagnosticsAgent` inheriting from it? *(Answer: `Protocol` uses structural subtyping—any class with matching `name: str` and `.handle(...)` signature automatically satisfies it.)*
3. Why does `SupervisorOrchestrator.run` check `if handoffs >= max_handoffs:` before invoking the worker? *(Answer: Checking beforehand enforces `max_handoffs` as a strict upper bound, preventing an extra unbudgeted step.)*
4. What is the purpose of `VerifierAgent` in a multi-agent workflow? *(Answer: It acts as an independent quality gate checking that real evidence was collected before approving completion.)*
5. Why should `current` be checked with `while current is not None:` rather than `while current:`? *(Answer: An empty string `""` is falsy and would silently exit the loop instead of catching an invalid worker name.)*
