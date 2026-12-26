# Complete Curriculum: Python to Enterprise Agentic AI (v2 — Beginner to Expert)

This curriculum takes a complete beginner through **75 focused, step-by-step lessons across 16 clearly named modules**—from your very first `print()` statement to building, securing, evaluating, and operating Enterprise Agentic AI systems.

Every lesson follows a **strict zero-forward-reference rule**: code examples only use Python concepts taught in the current or earlier lessons.

---

## Phase 1: Absolute Beginner Python (Modules 01–04 · 20 Lessons)
> **Rule:** Zero `def`, zero `try`/`except`, zero type hints, zero `if __name__ == "__main__"`. Scripts run cleanly from top to bottom.

### Module 01 — Getting Started (`module_01_getting_started`)
* **Lesson 01:** Your First Python Program (`print()`, comments `#`, top-to-bottom execution, running `.py` files) -> *Agentic AI: printing an agent startup banner & log lines*
* **Lesson 02:** Variables & Assignment (`=`, naming rules, `snake_case`, updating variables, constants) -> *Agentic AI: agent name, model name, step counter*
* **Lesson 03:** Core Data Types (`str`, `int`, `float`, `bool`, `None`, `type()`) -> *Agentic AI: `temperature`, `max_steps`, `strict_mode`, `last_error`*
* **Lesson 04:** Numbers & Arithmetic (`+`, `-`, `*`, `/`, `//`, `%`, `**`, order of operations, `round()`) -> *Agentic AI: token estimate (`len // 4`) & API cost math*
* **Lesson 05:** User Input & Type Casting (`input()`, `int()`, `float()`, `str()`, `bool()`) -> *Agentic AI: interactive token & API cost calculator*
* **Mini-Project:** *Agent Startup & Token Cost Calculator* (`project_agent_cost_calculator`)

### Module 02 — Text & Prompts (`module_02_text_and_prompts`)
* **Lesson 06:** Strings, Quotes & Escape Characters (`'...'`, `"..."`, `\n`, `\t`, `\"`, raw strings `r"..."`, triple quotes `"""..."""`) -> *Agentic AI: system vs. user prompts containing JSON*
* **Lesson 07:** Joining & Repeating Strings (`+`, `*`, parenthesized multi-line joining, `len()`) -> *Agentic AI: assembling multi-part prompts & log dividers*
* **Lesson 08:** String Methods & Immutability (`.strip()`, `.lower()`, `.upper()`, `.title()`, `.replace()`, `.startswith()`, `.endswith()`, `.count()`, chaining) -> *Agentic AI: cleaning messy customer emails & tickets*
* **Lesson 09:** F-Strings & Formatting (`f"{var}"`, expressions, `:.2f`, `:.6f`, `{{ }}` for literal JSON, `!r`, alignment) -> *Agentic AI: dynamic prompt templates & cost telemetry*
* **Lesson 10:** String Indexing & Slicing (`[0]`, `[-1]`, `[start:stop]`, `[::step]`, `.find()`) -> *Agentic AI: truncating oversized prompts safely*
* **Mini-Project:** *Prompt Template Builder & Input Cleaner* (`project_prompt_builder`)

### Module 03 — Decisions & Routing (`module_03_decisions_and_routing`)
* **Lesson 11:** Comparisons & Membership (`==`, `!=`, `<`, `<=`, `>`, `>=`, `in`, `not in`, case-sensitivity) -> *Agentic AI: detecting `"503"`, `"outage"`, `"invoice"`*
* **Lesson 12:** Truthiness & `None` Checks (truthy/falsy values, `is None`, `is not None` vs. `==`) -> *Agentic AI: detecting blank tickets or missing errors*
* **Lesson 13:** `if`, `elif`, `else` & Indentation (colons `:`, 4-space blocks, branch ordering) -> *Agentic AI: deterministic intent router*
* **Lesson 14:** Boolean Logic (`and`, `or`, `not`, precedence, classic `"a" or "b" in text` trap) -> *Agentic AI: combining tier + status + approval flags*
* **Lesson 15:** Safety Gates & Nested Decisions (nested `if` vs. flat `elif`, safety-first ordering, ternary `a if cond else b`) -> *Agentic AI: 3-tier autonomy ladder + approval gate*
* **Small Project:** *Smart Support Ticket Router & Safety Gate* (`project_ticket_router`)

### Module 04 — Loops & Agent Step Guards (`module_04_loops_and_step_guards`)
* **Lesson 16:** `for` Loops & `range()` (`range(stop)`, `range(start, stop, step)`, iterating strings) -> *Agentic AI: numbering steps & scanning text*
* **Lesson 17:** `while` Loops & Counters (`while`, `+=`/`-=`, preventing infinite loops) -> *Agentic AI: hard `max_steps` ceiling*
* **Lesson 18:** `break`, `continue` & Loop `else` (incrementing before `continue`, early exit) -> *Agentic AI: stopping on resolution & skipping noise*
* **Lesson 19:** Nested Loops & Accumulators (totals, counters, status flags, nested iteration) -> *Agentic AI: checking multiple services per ticket*
* **Lesson 20:** Interactive CLI Loops (`while True:`, quit commands, input validation) -> *Agentic AI: multi-turn interactive triage shell*
* **Small Project:** *Interactive Bounded Triage Loop* (`project_bounded_triage_loop`)

---

## Phase 2: Data Structures, Functions & Real Engineering (Modules 05–08 · 21 Lessons)

### Module 05 — Collections & Agent Memory (`module_05_collections_and_memory`)
* **Lesson 21:** Lists Basics (`[]`, indexing, updating, `.append()`, `.insert()`, `.pop()`, `.remove()`, `.extend()`, `len()`) -> *Agentic AI: storing observations & message buffers*
* **Lesson 22:** List Slicing, Copying & `.join()` (`[start:stop]`, `[-N:]`, chained slices, `-0:` trap, `.copy()` vs. aliasing) -> *Agentic AI: sliding-window context with pinned system prompt*
* **Lesson 23:** Tuples & Unpacking (`()`, immutability, `(x,)`, unpacking, `enumerate()`) -> *Agentic AI: tamper-proof `(step, tool, outcome)` audit log*
* **Lesson 24:** Dictionaries Basics (`{k: v}`, `KeyError`, `.get()`, updating/deleting, `.keys()`, `.values()`, `.items()`) -> *Agentic AI: structured messages & account lookup tables*
* **Lesson 25:** Sets & Permissions (`set()` vs. `{}`, `.add()`, `O(1)` lookup, hashability, `-`/`&`/`|`, `sorted()`) -> *Agentic AI: RBAC tool sets & visited URL deduplication*
* **Lesson 26:** Nested Collections (lists of dicts, dicts of lists, deep lookup) -> *Agentic AI: rich conversation memory with metadata*
* **Small Project:** *Conversation Memory & Sliding-Window Manager* (`project_memory_manager`)

### Module 06 — Functions & The ReAct Tool Loop (`module_06_functions_and_tools`)
* **Lesson 27:** Defining Functions (`def`, parameters vs. arguments, docstrings, `return` vs. `print()`) -> *Agentic AI: packaging checks as callable agent tools*
* **Lesson 28:** Arguments, Defaults & Tuple Returns (keyword args, default values, mutable default trap `items=[]`, `*args`/`**kwargs`) -> *Agentic AI: configurable tools & `(action, arg)` returns*
* **Lesson 29:** Scope & Pure Functions (local vs. global scope, avoiding global mutation, pure vs. side-effect) -> *Agentic AI: predictable, testable agent tools*
* **Lesson 30:** First-Class Functions & `lambda` (functions as values, dispatch dicts, `sorted(key=lambda ...)`) -> *Agentic AI: dynamic Tool Registry*
* **Lesson 31:** Comprehensions & Transforms (list/dict/set comprehensions, `if` filters, generator expressions) -> *Agentic AI: filtering observations & pruning memory*
* **Lesson 32:** JSON & The ReAct Loop (`json.loads`, `json.dumps`, structured tool calls, Think-Act-Observe) -> *Agentic AI: full tool-dispatching ReAct loop*
* **Medium Project:** *Tool-Dispatching ReAct Support Agent* (`project_react_tool_agent`)

### Module 07 — Modules, Files, Errors & Safety (`module_07_files_errors_and_safety`)
* **Lesson 33:** Imports, Modules & Environments (`import`, `from ... import`, `if __name__ == "__main__":`, `venv`, `pip`, `os.environ`) -> *Agentic AI: multi-file agent structure & safe secrets*
* **Lesson 34:** `pathlib.Path` & Directories (`Path`, `/`, `.parent`/`.stem`/`.suffix`, `.mkdir`, `.exists`, `tempfile`) -> *Agentic AI: cross-platform agent workspaces*
* **Lesson 35:** Reading & Writing Files & JSONL (`.read_text()`, `.write_text()`, `with open(...)`, `"r"/"w"/"a"`, UTF-8, CSV, `.jsonl`) -> *Agentic AI: append-only `.jsonl` audit logs*
* **Lesson 36:** Workspace Sandboxing (`.resolve()`, `.is_relative_to()`, blocking `../` & absolute paths) -> *Agentic AI: path-traversal-proof file tools*
* **Lesson 37:** Exceptions, Custom Errors & Retries (`try`/`except`/`else`/`finally`, `raise`, custom exceptions, backoff) -> *Agentic AI: structured error observations & self-healing*
* **Medium Project:** *Sandboxed Self-Healing Log-Analysis Agent* (`project_sandboxed_log_agent`)

### Module 08 — Debugging, Logging & Testing (`module_08_debugging_logging_and_tests`)
* **Lesson 38:** Reading Tracebacks & Debugging (reading stack traces, 8 common Python errors, systematic checks) -> *Agentic AI: diagnosing broken tool calls & loops*
* **Lesson 39:** Structured Logging (`logging`, levels, formatters, JSON log records, file handlers) -> *Agentic AI: searchable audit trails*
* **Lesson 40:** Unit Testing with `unittest` (`assert`, `TestCase`, `setUp`, `assertEqual`, `assertRaises`) -> *Agentic AI: automated routing & safety tests*
* **Lesson 41:** Mocking & Deterministic Tests (dependency seams, fakes/stubs, `unittest.mock.patch`) -> *Agentic AI: testing agents offline with zero cost*
* **Medium Project:** *Tested & JSON-Logged File-Ops Agent Suite* (`project_tested_log_agent`)

---

## Phase 3: Modern Typed Python, APIs & Concurrency (Modules 09–12 · 17 Lessons)

### Module 09 — Classes & Agent State (`module_09_classes_and_agent_state`)
* **Lesson 42:** Classes, Objects, `__init__` & `self` (blueprints, instances, attributes, methods) -> *Agentic AI: budget counters & agent sessions*
* **Lesson 43:** Encapsulation & Composition (`_private`, `@property`, composition over inheritance) -> *Agentic AI: Planner + ToolExecutor + Memory*
* **Lesson 44:** `@dataclass` & `default_factory` (auto `__init__`/`__repr__`/`__eq__`, nested dataclasses) -> *Agentic AI: `Message`, `ToolResult`, `AgentState`*
* **Lesson 45:** Frozen Dataclasses & Snapshots (`frozen=True`, `replace()`, `asdict()`) -> *Agentic AI: immutable audit events & snapshots*
* **Medium Project:** *Object-Oriented Agent State & Session Manager* (`project_stateful_agent_core`)

### Module 10 — Typing, Protocols & Validation (`module_10_typing_and_contracts`)
* **Lesson 46:** Type Hints, Unions & `Literal` (`str | None`, `Literal`, `Callable`, type aliases) -> *Agentic AI: explicit tool & state contracts*
* **Lesson 47:** `Protocol` & ABCs (structural subtyping, `...`, `abc.ABC`, dependency injection) -> *Agentic AI: swappable LLM providers*
* **Lesson 48:** Schema Validation & Retry-with-Feedback (runtime checks, `Enum`, optional `pydantic` bridge) -> *Agentic AI: self-correcting structured outputs*
* **Lesson 49:** Closures, Decorators & Generators (closures, `@decorator`, `wraps`, `yield`) -> *Agentic AI: `@tool` decorator & event generators*
* **Medium-Large Project:** *Typed Multi-Tool Agent SDK* (`project_typed_agent_sdk`)

### Module 11 — HTTP & Real LLM APIs (`module_11_http_and_llm_apis`)
* **Lesson 50:** HTTP Basics & Status Codes (`GET`/`POST`, headers, `200`/`400`/`401`/`429`/`500`, timeouts) -> *Agentic AI: anatomy of LLM REST calls*
* **Lesson 51:** JSON APIs with `urllib.request` (POST JSON, auth headers, error handling, local mock server) -> *Agentic AI: zero-dependency LLM HTTP client*
* **Lesson 52:** Rate Limits, Backoff & Secret Hygiene (`Retry-After`, jittered backoff, env vars) -> *Agentic AI: resilient LLM API wrapper*
* **Lesson 53:** Live LLM Adapter Patterns (normalizing payloads, tool-call JSON, optional `httpx` notes) -> *Agentic AI: swapping simulated & live LLM APIs*
* **Medium-Large Project:** *Resilient LLM HTTP Client & Local Mock API Server* (`project_llm_api_client`)

### Module 12 — Async Concurrency & Streaming (`module_12_async_and_streaming`)
* **Lesson 54:** Sync vs. Async & Event Loops (`async def`, `await`, `asyncio.run`, `asyncio.sleep`) -> *Agentic AI: non-blocking tool execution*
* **Lesson 55:** Async Context Managers & Non-Blocking Tools (`async with`, wrapping async I/O) -> *Agentic AI: async search/DB/API tool wrappers*
* **Lesson 56:** `asyncio.gather` & `TaskGroup` (parallel tasks, structured cancellation, error handling) -> *Agentic AI: parallel research fan-out*
* **Lesson 57:** Semaphores, Timeouts & Rate Limits (`asyncio.Semaphore`, `asyncio.timeout`) -> *Agentic AI: respecting API RPM/TPM limits*
* **Lesson 58:** Async Generators & SSE Streaming (`async for`, async `yield`, parsing `data:` events) -> *Agentic AI: live token & status streaming*
* **Large Project:** *Concurrent Deep-Research Agent with Streaming* (`project_concurrent_research_agent`)

---

## Phase 4: Persistence, RAG, Graphs, MCP & Enterprise Production (Modules 13–16 · 17 Lessons)

### Module 13 — SQL & Durable Memory (`module_13_sql_and_memory`)
* **Lesson 59:** SQL Basics with `sqlite3` (`CREATE TABLE`, `INSERT`, `SELECT`, `WHERE`, `UPDATE`, `DELETE`) -> *Agentic AI: persistent tickets & session logs*
* **Lesson 60:** Parameterized Queries & Transactions (`?`, preventing SQL injection, `with conn:`) -> *Agentic AI: safe, injection-proof SQL tools*
* **Lesson 61:** Checkpointing & Crash Recovery (saving/loading `AgentState` JSON by `session_id`) -> *Agentic AI: resumable multi-turn workflows*
* **Lesson 62:** Long-Term Memory & Summaries (episodic vs. semantic memory, rolling summaries, TTL) -> *Agentic AI: cross-session user memory*
* **Large Project:** *Persistent SQLite-Checkpointed Support Agent* (`project_persistent_support_agent`)

### Module 14 — Hybrid RAG & Citations (`module_14_rag_and_citations`)
* **Lesson 63:** Document Loading & Chunking (overlapping chunks, preserving source metadata) -> *Agentic AI: preparing policies & runbooks*
* **Lesson 64:** Keyword Search (TF-IDF & BM25) (tokenization, stop words, term weighting) -> *Agentic AI: exact error codes & policy IDs*
* **Lesson 65:** Embeddings & Cosine Similarity (vectors, dot product, pure-Python cosine math) -> *Agentic AI: semantic similarity retrieval*
* **Lesson 66:** Hybrid Retrieval & RRF (combining keyword + vector ranks via Reciprocal Rank Fusion) -> *Agentic AI: production Hybrid RAG*
* **Lesson 67:** Grounding & Citation Verification (`re` regex, span matching, faithfulness scoring) -> *Agentic AI: blocking hallucinated claims*
* **Large Project:** *Enterprise Policy Copilot with Hybrid RAG & Citation Guard* (`project_hybrid_rag_copilot`)

### Module 15 — State Graphs, MCP & Approvals (`module_15_graphs_mcp_and_hitl`)
* **Lesson 68:** Cyclic State Graphs (nodes, conditional edge routers, recursion limits) -> *Agentic AI: LangGraph-style `StateGraph` engine*
* **Lesson 69:** JSON-RPC 2.0 & `stdio` Protocols (request/response/error envelopes, message framing) -> *Agentic AI: inter-process tool messaging*
* **Lesson 70:** MCP Servers & Clients (`tools/list`, `tools/call`, schemas, `FastMCP` bridge) -> *Agentic AI: decoupled sandboxed tool servers*
* **Lesson 71:** Human-in-the-Loop (HITL) Approvals (interrupts, pending queues, resume tokens) -> *Agentic AI: sign-off before high-risk actions*
* **Large Project:** *Decoupled Ops Agent over MCP with Checkpoints & HITL* (`project_mcp_hitl_ops_agent`)

### Module 16 — Multi-Agent Ops, Security & Evals (`module_16_enterprise_agent_ops`)
* **Lesson 72:** Multi-Agent Orchestration (Supervisor, specialists, `HandoffPacket`, `max_handoffs`, Verifier) -> *Agentic AI: coordinated agent teams*
* **Lesson 73:** Guardrails, RBAC & PII Redaction (prompt-injection isolation, RBAC, redaction, cost breakers) -> *Agentic AI: deterministic safety boundaries*
* **Lesson 74:** Observability & Trace Spans (correlation IDs, nested spans, latency/token/cost metrics) -> *Agentic AI: OpenTelemetry-style tracing*
* **Lesson 75:** Automated Agent Evals & CI (golden sets, red-teaming, trajectory, faithfulness, LLM-as-a-judge) -> *Agentic AI: regression testing before deploy*
* **Flagship Capstone:** *Enterprise Incident & FinOps Multi-Agent Platform* (`project_enterprise_incident_finops_platform`)
