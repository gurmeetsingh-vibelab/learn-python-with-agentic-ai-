# Lesson 22: Multi-Agent Orchestration & Bounded Handoffs

Welcome to Module 8! Up to now, you have built single-agent loops that call tools, remember state, and pause for human approval. In this lesson, you will learn how to scale from one overloaded agent into a **coordinated team of narrow specialists**—with strict structural contracts and loop-safety budgets so agents can collaborate without spiraling out of control.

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
| **`dict[str, object]`** | Type hint for a dictionary with string keys whose values can be any Python object (`str`, `list`, `bool`, `None`, etc.). | `state: dict[str, object] = {"notes": notes}` |
| **Dict Comprehension** | One-line expression that builds a dictionary by looping over an iterable (`{key: value for item in items}`). | `{s.name: s for s in specialists}` |
| **`_private` Attribute** | Naming convention (leading underscore) signaling that an attribute is internal to the class and shouldn't be mutated directly from outside. | `self._workers: dict[str, WorkerFn] = {}` |
| **`list.extend()` vs. `.append()`** | `.append(x)` adds `x` as a single item; `.extend(xs)` unpacks every element from `xs` into the target list. | `evidence.extend(["item1", "item2"])` |
| **`is not None`** | Identity check testing whether a variable holds an actual value rather than the singleton `None` sentinel. | `while current is not None:` |
| **`max_handoffs` Loop Guard** | A hard counter checked *before* each worker runs so two agents bouncing back and forth (`A -> B -> A`) cannot loop forever. | `if handoffs >= max_handoffs: return {"completed": False, ...}` |
| **`lambda` Function** | An inline, anonymous single-expression function useful for small transformations or quick test stubs. | `lambda s: s.upper()` |
| **`-> None`** | Return type annotation indicating a function or method performs an action (like mutating state or printing) and returns nothing (`None`). | `def register(self, name: str, worker: WorkerFn) -> None:` |
| **`if __name__ == "__main__":`** | Entry-point guard ensuring demo or test code runs only when the file is executed directly, not when imported as a module. | `if __name__ == "__main__": main()` |
| **Supervisor Pattern** | Architecture where one router classifies a request, delegates to a narrow specialist, and tracks handoffs until completion. | `SupervisorOrchestrator.pick_initial_worker(goal)` |
| **Independent Verifier** | A separate agent that inspects gathered evidence before final approval so the worker that produced an answer does not grade itself. | `VerifierAgent.handle(...)` |

---

## Part 1: Core Python — Every Concept & Syntax Used in Lesson 22

### 1.1 Composition Over Monolithic Classes (and `lambda` Pipelines)
Imagine you are building an operations assistant that handles server outages, billing refunds, and quality audits. If you cram all three into one 500-line `MegaAgent` class, every new feature tangles with every old feature. **Composition** takes the opposite approach: you build small, single-purpose objects and assemble them inside a coordinator.

- Each specialist owns one narrow responsibility (`DiagnosticsAgent`, `FinOpsAgent`, `VerifierAgent`).
- The coordinator (`SupervisorOrchestrator`) holds references to those objects in a dictionary (`self._workers`) instead of inheriting from them.

You can see this same idea at a tiny scale using `lambda` functions in Part A of `example_22.py`:
```python
sample_workers = {
    "upper": lambda s: s.upper(),      # Anonymous function: takes `s`, returns `s.upper()`
    "exclaim": lambda s: s + "!",      # Anonymous function: takes `s`, appends "!"
}
val = sample_workers["exclaim"](sample_workers["upper"]("multi agent"))
# Step 1: sample_workers["upper"]("multi agent") -> "MULTI AGENT"
# Step 2: sample_workers["exclaim"]("MULTI AGENT") -> "MULTI AGENT!"
```
Notice how `lambda param: expression` creates a quick one-line function without needing `def`. Storing functions in a `dict` by name lets you look them up dynamically and compose them (`f(g(x))`) without writing a single `if/elif` chain.

### 1.2 `@dataclass`, `field(default_factory=list)`, and Union Types (`str | None`)
When specialists pass work to each other, they need a clean, predictable envelope. Look at `HandoffPacket`:
```python
from dataclasses import dataclass, field

@dataclass
class HandoffPacket:
    worker: str
    summary: str
    evidence: list[str] = field(default_factory=list)
    next_worker: str | None = None
```
Every line here teaches an important Python rule:
1. **`@dataclass`**: A class decorator that reads your typed class attributes and automatically generates `__init__`, `__repr__`, and `__eq__`. You get a clean constructor without writing repetitive `self.worker = worker` boilerplate.
2. **Why `field(default_factory=list)` instead of `= []`?** In Python, default values on a class are evaluated *once* when the class is defined. If two `HandoffPacket` instances shared the same `[]`, appending evidence to packet A would silently mutate packet B! Python's `@dataclass` actually raises a `ValueError` to protect you if you try `evidence: list[str] = []`. Passing `field(default_factory=list)` tells Python: *"Call `list()` fresh every time a new `HandoffPacket` is created."*
3. **Union Type (`str | None = None`)**: The `|` operator (introduced in Python 3.10) means "either type A or type B". Here, `next_worker` can hold either a `str` (like `"verifier"`) or `None` (meaning *"no further handoff—stop the loop"*), and it defaults to `None` if omitted.

### 1.3 `typing.Protocol`, Structural Subtyping, and `...` (`Ellipsis`)
In `example_22.py`, `DiagnosticsAgent`, `FinOpsAgent`, and `VerifierAgent` do **not** inherit from a shared base class (`class DiagnosticsAgent(BaseAgent):`). Instead, we define a `Protocol`:
```python
from typing import Protocol

class SpecialistAgent(Protocol):
    name: str

    def handle(self, goal: str, shared_evidence: list[str]) -> HandoffPacket: ...
```
Think of `Protocol` as **type-checked duck typing** (also called *structural subtyping*):
- Any class that defines a `name: str` attribute and a `.handle(self, goal: str, shared_evidence: list[str]) -> HandoffPacket` method automatically satisfies `SpecialistAgent`—no inheritance required!
- **`...` (`Ellipsis`)**: In a `Protocol` method signature, `...` replaces the method body. It tells both human readers and static type checkers (`mypy`/`pyright`): *"This is just the interface contract; the real implementation lives on each concrete class."*
- **Class Attribute (`name = "diagnostics"`)**: Defined directly inside the class body, so every instance exposes `self.name` (and the supervisor can read `s.name` when registering workers).

### 1.4 Type Aliases & `Callable` Signatures (`exercise_22.py`)
In `exercise_22.py`, specialists are lightweight functions rather than classes. Look at how their signature is described:
```python
from typing import Callable

WorkerFn = Callable[[str, dict[str, object]], dict[str, object]]
```
Let's read `Callable[[Arg1, Arg2], ReturnType]` from the inside out:
- **Outer brackets `[..., ...]`**: Separate the parameter list (on the left) from the return type (on the right).
- **Inner brackets `[str, dict[str, object]]`**: Means the function takes **two** positional arguments: a `str` (`task`) and a `dict[str, object]` (`state`, whose keys are strings and whose values can be any Python `object`, such as a `list[str]`).
- **Return type `dict[str, object]`**: Means the function returns a dictionary with string keys (like `"note"` and `"next_agent"`).
- **Type Alias (`WorkerFn = ...`)**: Gives that long signature a short, readable name so method signatures like `def register(self, name: str, worker: WorkerFn) -> None:` stay clean. (`-> None` signals that `register` mutates `self._workers` and returns nothing.)

### 1.5 Dict Comprehensions, `_private` Attributes, `.extend()`, `.get()`, and `is not None`
Inside `SupervisorOrchestrator` (`example_22.py`), several everyday Python idioms work together:
- **`self._workers = {s.name: s for s in specialists}`**:
  - A **dict comprehension** builds `{"diagnostics": DiagnosticsAgent(), "finops": FinOpsAgent(), "verifier": VerifierAgent()}` in a single readable line.
  - The leading underscore in **`_workers`** is Python's convention for *"internal attribute—callers should use `.run(...)` or `.register(...)` rather than poking at this dict directly."*
- **`while current is not None:`**:
  - Always check for `None` using `is None` or `is not None` (identity comparison against Python's single `None` object). Never write `while current:`—if a worker accidentally returned an empty string `""`, `while current:` would treat `""` as falsy and silently exit instead of raising a `KeyError` on the invalid worker name!
- **`if not shared_evidence:`**:
  - In `VerifierAgent`, an empty list `[]` is falsy in Python, so `if not shared_evidence:` cleanly detects when zero evidence items were gathered.
- **`evidence.extend(packet.evidence)` vs. `evidence.append(packet.evidence)`**:
  - Suppose `evidence` is `["a"]` and `packet.evidence` is `["b", "c"]`.
  - `.extend(packet.evidence)` unpacks each element, producing `["a", "b", "c"]` (a flat `list[str]`).
  - `.append(packet.evidence)` would insert the list as a single nested item: `["a", ["b", "c"]]`!
- **`res.get("next_agent")` (`exercise_22.py`)**:
  - Safely fetches `"next_agent"` from a worker's result dict, returning `None` if the key is omitted rather than crashing with `KeyError`.

### 1.6 Bounded `while` Loops & Pre-Check Handoff Guards (`max_handoffs`)
Whenever workers nominate who runs next, two classic bugs can sneak into production:
1. A cyclic handoff (`"a" -> "b" -> "a" -> "b" ...`) that runs forever.
2. Checking the budget *after* invoking the worker, which creates an off-by-one bug where `max_handoffs=3` actually runs 4 workers!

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
In `exercise_22.py`, notice how `state` is initialized:
```python
notes: list[str] = []
state: dict[str, object] = {"notes": notes}
```
Because Python variables store **references** to objects, `state["notes"]` points to the exact same list object in memory as `notes`. When `run()` appends `str(res["note"])` to `notes`, any worker inspecting `state["notes"]` immediately sees every note recorded so far.

Finally, `if __name__ == "__main__": main()` ensures that demos or self-checks run only when you execute the script directly from the terminal, not when another module imports `SupervisorOrchestrator` or `SupervisorRouter`.

---

## Part 2: Agentic AI Concepts Explained Simply

### 2.1 Why Single-Agent Prompts Degrade at Scale
Putting every tool and every business policy into one giant LLM system prompt breaks down quickly in real enterprise systems:
1. **Tool Confusion:** Giving one model 25 unrelated tools (SQL queries, Kubernetes restarts, Stripe refunds, Slack posts) increases wrong tool selection and malformed arguments.
2. **Instruction Dilution:** Thousands of tokens of mixed SRE runbooks and finance policies compete for the model's attention, causing it to overlook critical constraints.
3. **Self-Grading Blindness:** Asking the same agent *"Did you answer accurately?"* often produces rubber-stamped approvals for its own hallucinations.

### 2.2 Supervisor + Specialists + Independent Verifier
Enterprise multi-agent architectures split work along clean, testable boundaries:
- **Supervisor / Router (`SupervisorOrchestrator`):** Classifies intent (`pick_initial_worker`), dispatches to the narrowest specialist, passes shared evidence forward, and enforces the `max_handoffs` budget.
- **Scoped Least Privilege:** `DiagnosticsAgent` only sees log/metric tools; `FinOpsAgent` only sees billing tools. Even if a diagnostics flow goes sideways, it has no access to refund tools.
- **Structured Handoff Contracts (`HandoffPacket`):** Instead of forwarding an entire 40-turn raw conversation transcript between workers (which bloats token cost and leaks noisy distractions), each specialist returns a compact `HandoffPacket` containing `summary`, `evidence`, and `next_worker`.
- **Independent Verifier (`VerifierAgent`):** Acts as a mandatory quality gate before returning to the user. Both `DiagnosticsAgent` and `FinOpsAgent` route to `"verifier"`, which rejects empty evidence and only clears the run when concrete findings exist.

#### Example 1: Specialist-to-Verifier Handoff Pipeline
```python
from module_08_enterprise_multi_agent_evals.lessons.lesson_22_multi_agent_orchestration_and_handoffs.example_22 import (
    DiagnosticsAgent,
    FinOpsAgent,
    SupervisorOrchestrator,
    VerifierAgent,
)

supervisor = SupervisorOrchestrator([DiagnosticsAgent(), FinOpsAgent(), VerifierAgent()])
report = supervisor.run("Investigate checkout-api 503 outage", max_handoffs=4)
print("Completed:", report["completed"])
print("Trace    :", report["trace"])
print("Evidence :", report["evidence"])
```
Output:
```text
Completed: True
Trace    : ['diagnostics: Identified post-deploy 503 spike.', 'verifier: VERIFIED 1 evidence item(s) for final report.']
Evidence : ['checkout-api: 503 error rate 14% after v3.2 deploy']
```

#### Example 2: Stopping a Cyclic `A -> B -> A` Handoff Loop with `max_handoffs`
```python
from module_08_enterprise_multi_agent_evals.lessons.lesson_22_multi_agent_orchestration_and_handoffs.example_22 import (
    HandoffPacket,
    SupervisorOrchestrator,
)

class PingAgent:
    name = "ping"
    def handle(self, goal: str, shared_evidence: list[str]) -> HandoffPacket:
        return HandoffPacket(worker=self.name, summary="pinged", evidence=["ping"], next_worker="pong")

class PongAgent:
    name = "pong"
    def handle(self, goal: str, shared_evidence: list[str]) -> HandoffPacket:
        return HandoffPacket(worker=self.name, summary="ponged", evidence=["pong"], next_worker="ping")

bounded = SupervisorOrchestrator([PingAgent(), PongAgent()])
bounded.pick_initial_worker = lambda goal: "ping"  # Start on "ping"
res = bounded.run("test loop", max_handoffs=3)
print("Completed:", res["completed"], "| Reason:", res["reason"])
print("Trace    :", res["trace"])
```
Output:
```text
Completed: False | Reason: max_handoffs_exceeded
Trace    : ['ping: pinged', 'pong: ponged', 'ping: pinged']
```

---

## Practice: Run the Example & Exercise

1. Run the worked example to observe `lambda` composition, `HandoffPacket` routing, and `VerifierAgent` checks:
   ```bash
   python module_08_enterprise_multi_agent_evals/lessons/lesson_22_multi_agent_orchestration_and_handoffs/example_22.py
   ```
2. Open [exercise_22.py](exercise_22.py), implement `SupervisorRouter.register` and `SupervisorRouter.run` (following the inline `WHAT WE ARE BUILDING`, `WHY IT MATTERS`, and `HOW IT WORKS` notes), and verify all assertions pass:
   ```bash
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
