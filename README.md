# Python to Enterprise Agentic AI — Complete Learning Journey (v2)

Welcome to **Learn Python with Agentic AI**: a beginner-first, step-by-step curriculum where **every single Python concept—from your very first `print()` to enterprise multi-agent platforms—is taught in small, deeply explained lessons using real Agentic AI examples and projects**.

Instead of cramming five topics into one lesson or jumping straight into code you haven't learned yet, **every lesson teaches 1–2 focused concepts**, explains every term in plain English, walks through the worked example **line by line**, shows **real Python error messages & fixes**, and enforces a **strict zero-forward-reference rule**.

> **Previous 8-module / 24-lesson version:** Safely preserved on git branch `backup/v1-8-modules`.

---

## Quick Start

- **Python version:** Python `3.11+` (verified on Python `3.12+` / `3.14`).
- **Zero-API-Key Design:** Every single module (`01`–`16`) runs **100% offline using the Python standard library** with deterministic simulated LLM adapters and local mock servers.

### Run a Lesson Example
```bash
python3 module_01_getting_started/lessons/lesson_01_your_first_program/example_01.py
```

### Run an Exercise & Its Reference Solution
```bash
python3 module_01_getting_started/lessons/lesson_01_your_first_program/exercise_01.py
python3 module_01_getting_started/lessons/lesson_01_your_first_program/solution_01.py
```

---

## Course Map (16 Modules · 75 Lessons · 16 Progressive Projects)

### Phase 1 — Absolute Beginner Python (No `def`, `try`, or type hints yet!)
| Module | Folder | Lessons | Project (Size) |
| :--- | :--- | :---: | :--- |
| **01** | `module_01_getting_started` | 01–05 | Agent Startup & Token Cost Calculator *(Tiny)* |
| **02** | `module_02_text_and_prompts` | 06–10 | Prompt Template Builder & Input Cleaner *(Tiny)* |
| **03** | `module_03_decisions_and_routing` | 11–15 | Smart Support Ticket Router & Safety Gate *(Small)* |
| **04** | `module_04_loops_and_step_guards` | 16–20 | Interactive Bounded Triage Loop *(Small)* |

### Phase 2 — Data Structures, Functions & Real Engineering
| Module | Folder | Lessons | Project (Size) |
| :--- | :--- | :---: | :--- |
| **05** | `module_05_collections_and_memory` | 21–26 | Conversation Memory & Sliding-Window Manager *(Small-Med)* |
| **06** | `module_06_functions_and_tools` | 27–32 | Tool-Dispatching ReAct Support Agent *(Medium)* |
| **07** | `module_07_files_errors_and_safety` | 33–37 | Sandboxed Self-Healing Log-Analysis Agent *(Medium)* |
| **08** | `module_08_debugging_logging_and_tests` | 38–41 | Tested & JSON-Logged File-Ops Agent Suite *(Medium)* |

### Phase 3 — Modern Typed Python, HTTP APIs & Concurrency
| Module | Folder | Lessons | Project (Size) |
| :--- | :--- | :---: | :--- |
| **09** | `module_09_classes_and_agent_state` | 42–45 | Object-Oriented Agent State & Session Manager *(Medium)* |
| **10** | `module_10_typing_and_contracts` | 46–49 | Typed Multi-Tool Agent SDK (`@tool` + Protocols) *(Med-Large)* |
| **11** | `module_11_http_and_llm_apis` | 50–53 | Resilient LLM HTTP Client & Mock API Server *(Med-Large)* |
| **12** | `module_12_async_and_streaming` | 54–58 | Concurrent Deep-Research Agent w/ Streaming *(Large)* |

### Phase 4 — Persistence, RAG, Graphs, MCP & Enterprise Production
| Module | Folder | Lessons | Project (Size) |
| :--- | :--- | :---: | :--- |
| **13** | `module_13_sql_and_memory` | 59–62 | Persistent SQLite-Checkpointed Support Agent *(Large)* |
| **14** | `module_14_rag_and_citations` | 63–67 | Policy Copilot w/ Hybrid RAG & Citation Guard *(Large)* |
| **15** | `module_15_graphs_mcp_and_hitl` | 68–71 | Decoupled Ops Agent over MCP + HITL Gate *(Large)* |
| **16** | `module_16_enterprise_agent_ops` | 72–75 | **Enterprise Incident & FinOps Multi-Agent Platform** *(Capstone)* |

See [`CURRICULUM.md`](CURRICULUM.md) for every lesson topic, and [`HIRING_PROJECTS_GUIDE.md`](HIRING_PROJECTS_GUIDE.md) for how these projects map to Agentic AI Engineer hiring interviews.

---

## Structure Inside Every Module & Lesson

```text
module_XX_<clear_name>/
├── README.md                  # Goals, lesson list, project brief & run commands
├── lessons/
│   └── lesson_NN_<topic>/
│       ├── notes_NN.md        # Glossary, step-by-step guide, line-by-line walkthrough, errors, quiz
│       ├── example_NN.py      # Clean runnable example (only concepts taught so far!)
│       ├── exercise_NN.py     # Guided hands-on challenge with [PASS]/[FAIL]/[TODO] checks
│       └── solution_NN.py     # Reference solution with clear step-by-step comments
└── project_<name>/
    ├── README.md              # Architecture, requirements & extension challenges
    ├── <app>.py               # Complete progressive project
    └── <check_or_test>.py     # Automated checks (simple checks in Modules 01–07; unittest in 08–16)
```

## Recommended Study Workflow

1. Read `notes_NN.md` carefully — every term, operator, and line of `example_NN.py` is explained.
2. Run `example_NN.py` and compare the output with the walkthrough trace.
3. Open `exercise_NN.py` and solve the `# TODO:` steps until every check prints `[PASS]`.
4. Compare your code with `solution_NN.py` only after trying (or if you get stuck).
5. Finish the module's `project_*/` to see all concepts from that module click together.
