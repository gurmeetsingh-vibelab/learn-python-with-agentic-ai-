# Project: Persistent SQLite-Checkpointed Support Agent

A zero-dependency Python 3.12+ support agent that ties together every concept from **Module 13**: `sqlite3` CRUD with `row_factory = sqlite3.Row`, strictly parameterized `?` queries, atomic `with conn:` transactions, composite-key JSON checkpointing with `ON CONFLICT ... DO UPDATE`, crash recovery, semantic vs. episodic long-term memory, TTL expiration pruning, and bounded rolling conversation summaries.

## Architecture

```mermaid
flowchart TD
    Caller["Caller / Restarted Process"] --> Agent["PersistentSupportAgent"]
    Agent --> CP["1. Load Latest Checkpoint\n(session_id, step)"]
    CP --> Loop["Step Loop:\nclassify_intent -> load_memory -> open_ticket -> compose_reply"]
    Loop --> Store["SupportStore (sqlite3, '?' params, with conn:)"]
    Store --> Tickets["tickets + agent_logs (atomic tx)"]
    Store --> Checkpoints["checkpoints (JSON upsert)"]
    Store --> Semantic["semantic_memory (user facts)"]
    Store --> Episodic["episodic_memory (events + TTL)"]
    Store --> Summary["session_summaries (rolling digest)"]
```

## Key Features

- **Crash Recovery & Idempotent Checkpoints:** Every step serializes `AgentState` to JSON and upserts `(session_id, step)` so a restarted process resumes at the exact next step without re-running completed work or duplicating tickets.
- **SQL Injection Immunity:** Every query uses `?` placeholders—payloads like `"' OR '1'='1"` and `"'; DROP TABLE tickets; --"` return empty results and leave tables untouched.
- **Atomic Transactions & Constraints:** Schema `CHECK` constraints validate ticket priority (`1..5`) and status values; `create_ticket_with_log()` and `update_ticket_status()` run inside `with self.conn:` so failures roll back both the ticket change and the audit log.
- **Cross-Session Long-Term Memory:** Stores durable user preferences (`reply_style`, `tier`, `timezone`) in `semantic_memory` and time-stamped events with optional TTL expiration in `episodic_memory`.
- **Tiny Context Windows:** `fold_rolling_summary()` keeps running conversation digests strictly bounded by `max_summary_chars`.
- **Zero Repo Pollution:** Both the demo and unit tests use `:memory:` or `tempfile.TemporaryDirectory()`, leaving zero `.db` files in the repository.

## Configuration Options (`PersistentSupportAgent`)

| Parameter | Default | Purpose |
| :--- | :---: | :--- |
| `store` | *(required)* | `SupportStore` connected to `:memory:` or a `.db` file path |
| `max_summary_chars` | `240` | Maximum character budget for the rolling session summary |
| `recent_turns_window` | `2` | Number of newest turns kept verbatim alongside the summary |
| `episode_ttl_seconds` | `604800.0` (7 days) | Default expiration TTL for newly logged episodic events |

## Run & Test Commands

Run from the repository root (`learn-python-with-agentic-ai-`):

```bash
python3 module_13_sql_and_memory/project_persistent_support_agent/persistent_agent.py
python3 -m unittest discover -s module_13_sql_and_memory/project_persistent_support_agent -p "test_*.py" -v
```
