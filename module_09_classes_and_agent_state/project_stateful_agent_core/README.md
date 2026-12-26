# Module 09 Project — Object-Oriented Agent State & Session Manager

A medium engineering project uniting **classes, `@property` encapsulation, composition over inheritance, `@dataclass` with `default_factory`, and frozen JSON-ready snapshots** into a single offline agent runtime core.

---

## Files

- [`agent_core.py`](agent_core.py) — Modular stateful agent core built with Python 3.12 stdlib:
  - Frozen data records: `Message`, `ToolResult`, `AuditEvent`, `SessionSnapshot`
  - Mutable session state: `AgentState` using `field(default_factory=...)` for independent lists and dicts
  - Encapsulated components:
    - `BudgetGuard` (`_max_steps`, `_token_limit`, `_steps_used`, `_tokens_used`, validated `@property` setters rejecting `bool`/non-`int`/`<= 0`)
    - `MemoryStore` (returns defensive list copies so callers cannot corrupt internal history)
    - `ToolRegistry` (executes named tools safely and returns structured `ToolResult` errors instead of crashing)
  - Composed orchestrator: `AgentSession` ("has-a" `state`, `budget`, `memory`, `tools`) with class counter `total_sessions_created`, `record_user_prompt()`, `run_tool()`, `finish()`, `snapshot()`, and `save_snapshot()`
  - Snapshot helpers: `snapshot_to_json()`, `snapshot_from_json()`, `restore_session()`, and `update_snapshot_metadata()` (via `dataclasses.replace()`)
  - Self-contained offline demo in `run_demo()` using `tempfile.TemporaryDirectory()` (zero leftover files)
- [`test_agent_core.py`](test_agent_core.py) — 12-test `unittest` suite covering:
  1. Class attribute `total_sessions_created` incrementing per instance with isolated state
  2. `BudgetGuard` validation rejecting `0`, negatives, `bool`, and strings
  3. `BudgetGuard` enforcing token limits cleanly
  4. `MemoryStore` defensive copy protection against external mutation
  5. `ToolRegistry` handling happy path, unknown tools, and crashing tools
  6. `AgentState` independent `default_factory` containers
  7. Frozen `AuditEvent` and `SessionSnapshot` raising `FrozenInstanceError`
  8. `AgentSession.run_tool()` updating budget, memory, state, and audit trail together
  9. `AgentSession.run_tool()` transitioning to `budget_exhausted` cleanly
  10. `snapshot_to_json()` / `snapshot_from_json()` round-trip and `replace()` helper
  11. Saving to disk and resuming remaining budget/state via `restore_session()`
  12. Completed session blocking further tool calls with `RuntimeError`

---

## Run Commands

Run these from the repository root (`learn-python-with-agentic-ai-`):

```bash
# Run the offline save-and-resume demo (uses a temporary directory)
python3 module_09_classes_and_agent_state/project_stateful_agent_core/agent_core.py

# Run the full unittest suite
python3 -m unittest discover -s module_09_classes_and_agent_state/project_stateful_agent_core -p "test_*.py" -v
```
