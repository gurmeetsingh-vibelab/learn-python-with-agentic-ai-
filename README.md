# Python to Enterprise Agentic AI — Complete Learning Journey

Welcome to **Agentic Python Journey**: a structured, hands-on curriculum where **every Python concept—from your very first variable to enterprise distributed systems—is taught through building real AI agents**.

Instead of toy `print("Hello World")` or generic calculator scripts, you learn Python by assembling the exact building blocks used by modern Agentic AI Engineers: **prompt templates, tool registries, ReAct loops, retry/recovery, typed contracts, async tool fan-out, hybrid RAG, MCP servers, stateful graphs, human-in-the-loop (HITL) approvals, guardrails, and automated agent evals**.

---

## Quick Start

- **Python version:** Python `3.11+` (verified on Python `3.14.3`).
- **Zero-API-Key Design for Core Learning:** Modules 01–04 run 100% with the Python standard library using deterministic simulated LLM adapters so anyone can learn, debug, and test offline without paid keys. Advanced modules add optional adapters for live LLMs, MCP, and LangGraph.

### Run a Lesson Example
```bash
python module_01_python_agent_foundations/lessons/lesson_01_variables_prompts_and_state/example_01.py
```

### Run Module Unit Tests
```bash
python -m unittest discover -s module_01_python_agent_foundations/project_cli_triage_agent -p "test_*.py" -v
python -m unittest discover -s module_02_data_structures_and_tool_memory/project_memory_and_tool_dispatcher -p "test_*.py" -v
python -m unittest discover -s module_03_resilience_files_and_testing/project_resilient_log_agent -p "test_*.py" -v
python -m unittest discover -s module_04_oop_typing_and_contracts/project_typed_agent_sdk -p "test_*.py" -v
python -m unittest discover -s module_05_async_concurrency_and_apis/project_concurrent_research_agent -p "test_*.py" -v
python -m unittest discover -s module_06_persistence_and_hybrid_rag/project_hybrid_rag_copilot -p "test_*.py" -v
python -m unittest discover -s module_07_graphs_mcp_and_hitl/project_mcp_hitl_ops_agent -p "test_*.py" -v
python -m unittest discover -s module_08_enterprise_multi_agent_evals/project_enterprise_incident_finops_platform -p "test_*.py" -v
```

---

## Course Map (8 Modules, 24 Lessons + 8 Projects)

| Module | Python Focus | Agentic AI Focus | Module Project | Status |
| :--- | :--- | :--- | :--- | :--- |
| **01** | Variables, Control Flow, Functions | Prompt Templates, Routing, ReAct Loop | CLI Support Ticket Triage Agent | Ready |
| **02** | Lists, Tuples, Dicts, Sets, JSON | Working Memory, Tool Registry, Token Budget | Tool-Dispatching Agent with Working Memory | Ready |
| **03** | `pathlib`, Exceptions, Logging, `unittest` | Sandboxed File Tools, Retries, Audit Trails | Self-Healing File-Ops & Log-Analysis Agent | Ready |
| **04** | OOP, Dataclasses, Protocols, Typing | Agent State Contracts, Swappable LLMs, Schemas | Typed Multi-Tool Agent SDK | Ready |
| **05** | `asyncio`, `TaskGroup`, Semaphores, HTTP | Parallel Tool Calls, Rate Limits, Streaming | Concurrent Deep-Research Agent | Ready |
| **06** | SQLite, Scoring, Text Search, Verification | Durable Checkpoints, Hybrid RAG, Citations | Enterprise Policy Copilot with Citation Guard | Ready |
| **07** | State Machines, IPC/JSON-RPC, Interrupts | Cyclic Agent Graphs, MCP Servers, HITL Gates | Decoupled Ops Agent over MCP + HITL | Ready |
| **08** | Architecture, Security, Telemetry, Benchmarks | Multi-Agent Ops, Guardrails, Evals (LLM-Judge) | **Enterprise Incident & FinOps Multi-Agent Platform** | Ready |

See [`CURRICULUM.md`](CURRICULUM.md) for the full lesson-by-lesson syllabus, and [`HIRING_PROJECTS_GUIDE.md`](HIRING_PROJECTS_GUIDE.md) for the breakdown of the highest-signal Agentic AI projects for getting hired today.

---

## Structure Inside Every Module

Each module follows a consistent, repeatable learning workflow:

```text
module_XX_<topic>/
├── README.md                  # Goals, concepts, and project brief
├── lessons/
│   ├── lesson_<NN>_<name>/
│   │   ├── notes_<NN>.md      # Core Python topics, Agentic AI connection, walkthrough, quiz
│   │   ├── example_<NN>.py    # Clean, runnable reference code
│   │   └── exercise_<NN>.py   # Hands-on challenge with built-in self-checks
│   ├── lesson_<NN+1>_<name>/
│   └── lesson_<NN+2>_<name>/
└── project_<name>/
    ├── README.md              # Architecture & requirements
    ├── <module_app>.py        # Complete module project
    └── test_<module_app>.py   # Automated unittest suite
```

## Recommended Study Method

1. Read `notes_<NN>.md` in each lesson and answer the quick check questions at the bottom.
2. Run `example_<NN>.py` and trace every line of output.
3. Complete `exercise_<NN>.py` until all assertions pass without modifying the test assertions.
4. Read the module's `project_*/README.md`, inspect the implementation, run its tests, and try the extension challenges.
