# Module 16 — Multi-Agent Ops, Security & Evals

Welcome to **Module 16**, the capstone module of Phase 4 (Persistence, RAG, Graphs, MCP & Enterprise Production) and the finale of the **Learn Python with Agentic AI** curriculum. Here you assemble production-grade engineering controls around your agents: **multi-agent orchestration**, **deterministic safety guardrails**, **OpenTelemetry-style observability**, and **automated evaluation CI gates**—all using 100% Python standard library.

---

## Learning Goals

By the end of this module, you will be able to:

1. Coordinate narrow, least-privilege specialist agents (`DiagnosticsAgent`, `FinOpsAgent`, `VerifierAgent`) behind a **Supervisor** using typed `HandoffPacket` dataclasses, `Protocol` interfaces, pre-check `max_handoffs` loop guards, and an independent Verifier that rejects empty evidence.
2. Enforce deterministic security boundaries with prompt-injection pattern detection and untrusted-data fencing, RBAC tool-permission policy engines, regex PII/secret redaction, and token/USD cost circuit breakers.
3. Instrument every agent run with `trace_id` / `span_id` / `parent_span_id` correlation IDs, context-manager timing spans (`time.perf_counter()`), structured token/cost/error recording, trace trees, and summary rollups.
4. Build automated evaluation suites with golden `EvalCase` datasets, adversarial prompt-injection red-team cases, deterministic metrics (task completion, tool trajectory accuracy, step efficiency, groundedness), deterministic LLM-as-a-judge rubrics, and CI pass/fail regression threshold gating.
5. Integrate **Modules 13–16** inside a single zero-dependency flagship capstone: **Enterprise Incident & FinOps Multi-Agent Platform** (Hybrid RAG citation grounding, MCP JSON-RPC 2.0 tool decoupling, SQLite checkpointing, HITL pause/resume, multi-agent orchestration, guardrails, tracing, automated evals, and full `unittest` coverage).

---

## Prerequisites

- **Modules 01–15** completed (collections, functions, error handling, `unittest`, OOP/dataclasses, `Protocol`/typing, HTTP concepts, `asyncio`, SQLite parameterized queries & checkpointing, Hybrid RAG & citation verification, cyclic state graphs, JSON-RPC 2.0 / MCP tool servers, and HITL approvals).
- **Python Version:** Python **3.11+** required. Verified on Python 3.12.16.
- **Zero Dependencies:** 100% Python standard library. All SQLite demos/tests use `:memory:` or cleaned-up storage so zero leftover `.db` or temp files remain.

---

## Lessons

| Lesson | Folder | Core Python Concepts | Agentic AI Tie-In |
| :---: | :--- | :--- | :--- |
| **72** | [`lessons/lesson_72_multi_agent_orchestration`](lessons/lesson_72_multi_agent_orchestration/notes_72.md) | `@dataclass`, `Protocol`, `Literal`, state tracking, pre-check loop guards | Supervisor + narrow specialists + `HandoffPacket` + independent Verifier |
| **73** | [`lessons/lesson_73_guardrails_rbac_and_pii`](lessons/lesson_73_guardrails_rbac_and_pii/notes_73.md) | `re` compiled patterns, policy dicts/sets, custom exceptions, threshold counters | Injection fencing, RBAC tool policy, PII/secret redaction, cost breakers |
| **74** | [`lessons/lesson_74_observability_and_traces`](lessons/lesson_74_observability_and_traces/notes_74.md) | `@contextmanager`, `time.perf_counter()`, `uuid`/`secrets`, tree reconstruction | OpenTelemetry-style nested trace spans, latency/token/cost rollups |
| **75** | [`lessons/lesson_75_automated_agent_evals`](lessons/lesson_75_automated_agent_evals/notes_75.md) | Scoring functions, rubrics, red-team datasets, exit-code gating | Golden evals, trajectory/groundedness metrics, judge rubric, CI gate |

---

## Flagship Capstone Project

- **[`project_enterprise_incident_finops_platform/`](project_enterprise_incident_finops_platform/README.md)** — *Enterprise Incident & FinOps Multi-Agent Platform*
  - Combines **Hybrid RAG** (BM25-style keyword + pure-Python cosine similarity via RRF + citation verification), **MCP Tool Server Decoupling** (JSON-RPC 2.0 `tools/list` & `tools/call` envelopes), **SQLite Checkpointing** (resumable session state with parameterized queries), **HITL Approval Pause/Resume** (interrupts & resume tokens for destructive remediation actions), **Supervisor + Specialists + Verifier Orchestration**, **Guardrails** (injection detection, RBAC, PII redaction, token/USD cost circuit breaker), and **Observability Trace Spans**.
  - Includes **`eval_suite.py`** (golden + adversarial red-team eval runner with CI regression threshold gating) and **`test_platform.py`** (comprehensive `unittest` suite covering every subsystem).

---

## Run Commands

Run these from the repository root (`learn-python-with-agentic-ai-`):

### Lesson 72 — Multi-Agent Orchestration
```bash
python3 module_16_enterprise_agent_ops/lessons/lesson_72_multi_agent_orchestration/example_72.py
python3 module_16_enterprise_agent_ops/lessons/lesson_72_multi_agent_orchestration/exercise_72.py
python3 module_16_enterprise_agent_ops/lessons/lesson_72_multi_agent_orchestration/solution_72.py
```

### Lesson 73 — Guardrails, RBAC & PII Redaction
```bash
python3 module_16_enterprise_agent_ops/lessons/lesson_73_guardrails_rbac_and_pii/example_73.py
python3 module_16_enterprise_agent_ops/lessons/lesson_73_guardrails_rbac_and_pii/exercise_73.py
python3 module_16_enterprise_agent_ops/lessons/lesson_73_guardrails_rbac_and_pii/solution_73.py
```

### Lesson 74 — Observability & Trace Spans
```bash
python3 module_16_enterprise_agent_ops/lessons/lesson_74_observability_and_traces/example_74.py
python3 module_16_enterprise_agent_ops/lessons/lesson_74_observability_and_traces/exercise_74.py
python3 module_16_enterprise_agent_ops/lessons/lesson_74_observability_and_traces/solution_74.py
```

### Lesson 75 — Automated Agent Evals & CI
```bash
python3 module_16_enterprise_agent_ops/lessons/lesson_75_automated_agent_evals/example_75.py
python3 module_16_enterprise_agent_ops/lessons/lesson_75_automated_agent_evals/exercise_75.py
python3 module_16_enterprise_agent_ops/lessons/lesson_75_automated_agent_evals/solution_75.py
```

### Flagship Capstone — Enterprise Incident & FinOps Multi-Agent Platform
```bash
python3 module_16_enterprise_agent_ops/project_enterprise_incident_finops_platform/platform_app.py
python3 module_16_enterprise_agent_ops/project_enterprise_incident_finops_platform/eval_suite.py
python3 -m unittest discover -s module_16_enterprise_agent_ops/project_enterprise_incident_finops_platform -p "test_*.py" -v
```
