# Complete Curriculum: Python to Enterprise Agentic AI

This curriculum takes a learner through **24 sequential lessons across 8 modules**—from core Python syntax to building, evaluating, securing, and deploying Enterprise Agentic AI systems.

---

## Phase 1: Python Core Through Single-Agent Mechanics

### Module 01 — Python Foundations & The Agent Loop (`module_01_python_agent_foundations`)
* **Lesson 01: Variables, Types, F-Strings & Prompt Templates**
  * Python: `str`, `int`, `float`, `bool`, naming, f-strings, multiline strings
  * Agentic AI: System/user prompt construction, model config (`temperature`, `max_tokens`), token estimation
* **Lesson 02: Control Flow & Deterministic Agent Routing**
  * Python: `if`/`elif`/`else`, comparisons, boolean logic, `for`/`while` loops, `break`/`continue`
  * Agentic AI: Intent classification routers, confidence thresholds, max-step loop guards
* **Lesson 03: Functions, Parameters & The Think-Act-Observe Loop**
  * Python: `def`, default args, keyword args, return values, docstrings, pure vs side-effect functions
  * Agentic AI: ReAct loop (`reason -> select_tool -> execute -> observe`), tool docstrings as agent hints
* **Module Project:** *CLI Support Ticket Triage Agent* (`project_cli_triage_agent`)

### Module 02 — Data Structures, Tool Registries & Agent Memory (`module_02_data_structures_and_tool_memory`)
* **Lesson 04: Lists, Tuples & Sliding Conversation History**
  * Python: `list`, indexing/slicing, `append`/`pop`, immutable `tuple` records
  * Agentic AI: Message buffers (`role`/`content`), system prompt pinning, sliding-window truncation
* **Lesson 05: Dictionaries, Sets & Dynamic Tool Registries**
  * Python: `dict` lookups/updates, `.get()`, nested dicts, `set` deduplication and membership
  * Agentic AI: Mapping tool names to Python callables + JSON schemas, allowed-tool RBAC sets, visited-URL dedup
* **Lesson 06: Comprehensions, JSON & Context-Window Budgeting**
  * Python: List/dict comprehensions, `json.loads`/`json.dumps`, sorting with `lambda`
  * Agentic AI: Parsing structured tool-call JSON payloads, pruning low-priority memory items to fit token budgets
* **Module Project:** *Tool-Dispatching Agent with Working Memory & Token Budgeter* (`project_memory_and_tool_dispatcher`)

### Module 03 — Files, Exceptions, Logging & Agent Testing (`module_03_resilience_files_and_testing`)
* **Lesson 07: `pathlib`, File I/O & Workspace Sandboxing**
  * Python: `Path`, `with open(...)`, CSV/JSONL files, path resolution & traversal checks
  * Agentic AI: Safe agent file tools that block `../` escape outside an allowed sandbox root
* **Lesson 08: Exceptions, Retries & Tool-Failure Recovery**
  * Python: `try`/`except`/`else`/`finally`, custom exceptions, retry backoff logic
  * Agentic AI: Feeding structured error observations back to the agent instead of crashing the loop
* **Lesson 09: Structured Logging, Audit Trails & Automated Tests**
  * Python: `logging`, JSON log formatting, `unittest` / `pytest` basics, mocking external calls
  * Agentic AI: Full trace logs of every tool invocation and deterministic testing of agent loops
* **Module Project:** *Self-Healing File-Ops & Log-Analysis Agent* (`project_resilient_log_agent`)

---

## Phase 2: Modern Typed Python & Concurrent Agent Runtimes

### Module 04 — OOP, Dataclasses, Protocols & Strict Tool Contracts (`module_04_oop_typing_and_contracts`)
* **Lesson 10: Classes, Dataclasses & Agent State Objects**
  * Python: `@dataclass`, `field(default_factory=...)`, methods, encapsulation
  * Agentic AI: Explicit `AgentState`, `Message`, and `ToolResult` domain models
* **Lesson 11: Protocols, ABCs & Swappable Providers**
  * Python: `typing.Protocol`, `abc.ABC`, dependency injection, composition over inheritance
  * Agentic AI: Swapping `MockLLMProvider` for `OpenAI`/`Gemini`/`Anthropic` without rewriting agent logic
* **Lesson 12: Type Hints, `Literal` & Strict Schema Validation**
  * Python: `Literal`, union types (`| None`), runtime validation, `pydantic.BaseModel` patterns
  * Agentic AI: Validating LLM JSON outputs with automatic retry-with-validation-error feedback
* **Module Project:** *Typed Multi-Tool Agent SDK* (`project_typed_agent_sdk`)

### Module 05 — Asyncio, HTTP APIs & Concurrent Tool Execution (`module_05_async_concurrency_and_apis`)
* **Lesson 13: `async`/`await`, Event Loops & Non-Blocking Tools**
  * Python: coroutines, `asyncio.run`, `asyncio.sleep`, async context managers
  * Agentic AI: Non-blocking tool wrappers for search, database, and HTTP APIs
* **Lesson 14: `TaskGroup`, Semaphores, Timeouts & Rate Limits**
  * Python: `asyncio.TaskGroup`, `asyncio.gather`, `asyncio.Semaphore`, `asyncio.timeout`
  * Agentic AI: Running 5 independent tool calls in parallel while respecting API RPM/TPM rate limits
* **Lesson 15: Streaming Responses & Real LLM HTTP Adapters**
  * Python: `async for`, async generators (`yield`), `httpx`/urllib streaming SSE parsing
  * Agentic AI: Streaming tokens and live tool-execution status events to a CLI or web UI
* **Module Project:** *Concurrent Deep-Research Agent with Streaming Progress & Rate Limiting*

---

## Phase 3: Persistence, Grounded RAG, MCP & Enterprise Multi-Agent Systems

### Module 06 — Persistence, Hybrid RAG & Grounded Citations (`module_06_persistence_and_hybrid_rag`)
* **Lesson 16: SQLite Checkpointing & Long-Term Agent Memory**
  * Python: `sqlite3`, parameterized SQL, transactions, session serialization
  * Agentic AI: Resuming multi-turn conversations and crashed workflows from checkpoints
* **Lesson 17: Document Chunking, Embeddings & Hybrid Retrieval**
  * Python: text splitting with overlap, TF-IDF/BM25 + cosine similarity math, Reciprocal Rank Fusion
  * Agentic AI: Combining keyword + semantic retrieval so agents don't miss exact IDs, error codes, or clauses
* **Lesson 18: Grounding Checks & Citation Verification**
  * Python: regex/span matching, verification pipelines, structured scoring
  * Agentic AI: Verifying every claim in an agent's answer maps to an actual retrieved chunk before responding
* **Module Project:** *Enterprise Policy & Runbook Copilot with Hybrid RAG & Citation Verifier*

### Module 07 — Stateful Agent Graphs, MCP Servers & Human-in-the-Loop (`module_07_graphs_mcp_and_hitl`)
* **Lesson 19: Cyclic State Graphs (`StateGraph` Architecture)**
  * Python: graph nodes as pure state-transition functions, conditional edge routers, recursion limits
  * Agentic AI: Building a lightweight LangGraph-compatible state machine (and mapping directly to `langgraph`)
* **Lesson 20: Model Context Protocol (MCP) — Decoupled Tool Servers**
  * Python: JSON-RPC over stdio/SSE, tool discovery (`tools/list`), tool invocation (`tools/call`), `FastMCP`
  * Agentic AI: Separating the agent "brain" from sandboxed tool "hands" via standardized MCP servers
* **Lesson 21: Human-in-the-Loop (HITL) Interrupts & Approvals**
  * Python: state snapshots, pending-action queues, resume tokens
  * Agentic AI: Pausing before high-risk actions (SQL writes, refunds, PR merges) for human sign-off
* **Module Project:** *Decoupled Ops Agent over MCP with SQLite Checkpoints & HITL Gate*

### Module 08 — Enterprise Agentic AI: Multi-Agent Ops, Guardrails, Observability & Evals (`module_08_enterprise_multi_agent_evals`)
* **Lesson 22: Multi-Agent Patterns (Supervisor, Specialist Workers, Verifier)**
  * Architecture: Handoff protocols, bounded context per worker, shared scratchpad state
* **Lesson 23: Enterprise Security & Reliability Guardrails**
  * Security: Prompt-injection isolation, RBAC tool permissions, PII redaction, token/cost circuit breakers
* **Lesson 24: Observability & Automated Agent Evals**
  * LLMOps: OpenTelemetry-style trace spans, latency/cost tracking, trajectory accuracy, faithfulness & LLM-as-a-judge CI suites
* **Capstone Project:** *Enterprise Incident & FinOps Multi-Agent Platform (FastAPI + MCP Servers + HITL + Eval Suite)*
