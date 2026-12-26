# Module 13 — SQL & Durable Memory

Welcome to **Module 13**. Up to now, your agents kept tickets, logs, and conversation history in plain Python lists and dicts that vanished on every restart. In this module, you will give agents **durable, crash-safe, injection-proof SQLite storage** and **cross-session long-term memory**—using 100% Python standard library.

---

## Learning Goals

By the end of this module, you will be able to:

1. Create and query SQLite databases (`:memory:` and temporary `.db` files) using `sqlite3` CRUD queries (`CREATE TABLE IF NOT EXISTS`, `INSERT`, `SELECT`, `WHERE`, `ORDER BY`, `LIMIT`, `UPDATE`, `DELETE`) and `row_factory = sqlite3.Row`.
2. Eliminate SQL injection vulnerabilities with `?` parameterized queries, insert batches with `executemany()`, guarantee atomic commit/rollback via `with conn:`, and handle `sqlite3.IntegrityError`.
3. Serialize `AgentState` dataclasses to JSON inside SQLite with composite primary keys `(session_id, step)`, perform idempotent upserts (`INSERT ... ON CONFLICT DO UPDATE`), and resume workflows after a crash.
4. Separate **episodic** (time-stamped events with TTL expiration) from **semantic** (durable user facts/preferences) memory tables and compact older turns into bounded rolling summaries to save LLM tokens.

---

## Prerequisites

- **Modules 01–12** completed (collections, functions, `with` context managers, `json`, error handling, `unittest`, dataclasses, `asdict`, `pathlib.Path`, `tempfile`).
- **Python Version:** Python **3.11+** (verified on Python **3.12.16**, SQLite **3.45.1**).
- **Zero Dependencies & Clean Repo:** 100% Python standard library. Every demo and test uses `:memory:` or `tempfile.TemporaryDirectory()` so zero `.db` files stay in the repository.

---

## Lessons

| Lesson | Folder | Core Python Concepts | Agentic AI Tie-In |
| :---: | :--- | :--- | :--- |
| **59** | [`lessons/lesson_59_sql_basics_with_sqlite3`](lessons/lesson_59_sql_basics_with_sqlite3/notes_59.md) | `sqlite3.connect(":memory:")` / temp files, `CREATE TABLE IF NOT EXISTS`, CRUD, `WHERE`, `ORDER BY`, `LIMIT`, `row_factory = sqlite3.Row` | Storing structured tickets, sessions, and agent logs durably |
| **60** | [`lessons/lesson_60_parameterized_queries_and_transactions`](lessons/lesson_60_parameterized_queries_and_transactions/notes_60.md) | `?` placeholders vs. f-string SQL injection, `executemany()`, `with conn:` commit/rollback, `CHECK`/`UNIQUE`, `IntegrityError` | Safe, injection-proof SQL tools for agents |
| **61** | [`lessons/lesson_61_checkpointing_and_resume`](lessons/lesson_61_checkpointing_and_resume/notes_61.md) | `AgentState` dataclass JSON serialization, composite PK `(session_id, step)`, `ON CONFLICT DO UPDATE` (upsert), load latest checkpoint | Durable multi-turn workflows surviving crashes & restarts |
| **62** | [`lessons/lesson_62_long_term_memory_and_summaries`](lessons/lesson_62_long_term_memory_and_summaries/notes_62.md) | Episodic vs. semantic memory tables, rolling conversation summaries, TTL expiration pruning by timestamp | Remembering user preferences across days while keeping context windows tiny |

---

## Module Project

- **[`project_persistent_support_agent/`](project_persistent_support_agent/README.md)** — *Persistent SQLite-Checkpointed Support Agent*
  - Combines `SupportStore` (6 tables: `tickets`, `checkpoints`, `semantic_memory`, `episodic_memory`, `session_summaries`, `agent_logs`), strictly parameterized queries, atomic `with self.conn:` transactions, composite-key JSON checkpointing with crash recovery, TTL pruning, and bounded rolling summaries.
  - Includes a 9-test `unittest` suite verifying crash/resume step skipping, idempotent completion & upserts, SQL injection defense, transactional rollback on `IntegrityError`, cross-session semantic memory, deterministic TTL pruning, rolling summary bounds, and validation checks.

---

## Run Commands

Run these from the repository root (`learn-python-with-agentic-ai-`):

### Lesson 59 — SQL Basics with `sqlite3`
```bash
python3 module_13_sql_and_memory/lessons/lesson_59_sql_basics_with_sqlite3/example_59.py
python3 module_13_sql_and_memory/lessons/lesson_59_sql_basics_with_sqlite3/exercise_59.py
python3 module_13_sql_and_memory/lessons/lesson_59_sql_basics_with_sqlite3/solution_59.py
```

### Lesson 60 — Parameterized Queries & Transactions
```bash
python3 module_13_sql_and_memory/lessons/lesson_60_parameterized_queries_and_transactions/example_60.py
python3 module_13_sql_and_memory/lessons/lesson_60_parameterized_queries_and_transactions/exercise_60.py
python3 module_13_sql_and_memory/lessons/lesson_60_parameterized_queries_and_transactions/solution_60.py
```

### Lesson 61 — Checkpointing & Crash Recovery
```bash
python3 module_13_sql_and_memory/lessons/lesson_61_checkpointing_and_resume/example_61.py
python3 module_13_sql_and_memory/lessons/lesson_61_checkpointing_and_resume/exercise_61.py
python3 module_13_sql_and_memory/lessons/lesson_61_checkpointing_and_resume/solution_61.py
```

### Lesson 62 — Long-Term Memory & Rolling Summaries
```bash
python3 module_13_sql_and_memory/lessons/lesson_62_long_term_memory_and_summaries/example_62.py
python3 module_13_sql_and_memory/lessons/lesson_62_long_term_memory_and_summaries/exercise_62.py
python3 module_13_sql_and_memory/lessons/lesson_62_long_term_memory_and_summaries/solution_62.py
```

### Module Project — Persistent SQLite-Checkpointed Support Agent
```bash
python3 module_13_sql_and_memory/project_persistent_support_agent/persistent_agent.py
python3 -m unittest discover -s module_13_sql_and_memory/project_persistent_support_agent -p "test_*.py" -v
```
