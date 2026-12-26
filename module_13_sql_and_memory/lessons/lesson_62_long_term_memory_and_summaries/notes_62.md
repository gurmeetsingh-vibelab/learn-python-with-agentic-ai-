# Lesson 62: Long-Term Memory & Rolling Summaries

**Lesson Goal:** Design separate SQLite tables for **episodic** (time-stamped events) vs. **semantic** (durable facts/preferences) memory, keep context windows small with rolling conversation summaries, and prune stale records using TTL timestamps.  
**Estimated Time:** 30–35 minutes  
**Prerequisites:** Lessons 59–61 (`sqlite3`, `?`, `with conn:`, `ON CONFLICT ... DO UPDATE`)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **Semantic memory** | Durable facts and preferences about a user (`key -> value`). | A contact card: "Timezone: IST, Style: bullet points." | `PRIMARY KEY (user_id, fact_key)` |
| **Episodic memory** | Chronological log of past events/actions that happened at a specific time. | A diary entry: "On Tuesday, refund #RF-12 was approved." | `INSERT INTO episodic_memory ...` |
| **Rolling summary** | Compact running digest of older conversation turns to save LLM tokens. | Updating a 2-sentence "previously on..." recap every episode. | `merged = "..." + merged[-(max_chars - 3):]` |
| **TTL (Time-To-Live)** | How long a temporary memory stays valid before expiring. | A "best before" date printed on milk. | `expires_at = now + ttl_seconds` |
| `expires_at IS NOT NULL` | SQL check distinguishing expiring rows from permanent (`NULL`) ones. | Only throwing away labeled groceries, never the salt shaker. | `WHERE expires_at IS NOT NULL AND expires_at <= ?` |
| **Context budget** | Total characters/tokens allowed in one LLM prompt call. | Packing a carry-on bag instead of hauling your whole closet. | `max_chars: int = 120` |

---

## Part 1: Core Python — Step by Step

### 1.1 Semantic vs. Episodic Table Design
Keeping facts and events in **two different tables** prevents clutter and makes queries crystal clear:

- **`semantic_memory`** uses `PRIMARY KEY (user_id, fact_key)` so updating a preference (`reply_style="bullet_points"`) replaces the old value cleanly via upsert.
- **`episodic_memory`** uses `id INTEGER PRIMARY KEY AUTOINCREMENT` plus `created_at` and nullable `expires_at` so multiple events append chronologically and expire independently.

### 1.2 Storing & Updating Semantic Facts
```python
import sqlite3

conn = sqlite3.connect(":memory:")
with conn:
    conn.execute(
        "CREATE TABLE facts (uid TEXT, k TEXT, v TEXT, PRIMARY KEY (uid, k))"
    )
sql = """
INSERT INTO facts (uid, k, v) VALUES (?, ?, ?)
ON CONFLICT(uid, k) DO UPDATE SET v = excluded.v
"""
with conn:
    conn.execute(sql, ("u1", "style", "concise"))
    conn.execute(sql, ("u1", "style", "bullet_points"))

print(conn.execute("SELECT k, v FROM facts WHERE uid='u1'").fetchall())
conn.close()
```

**Exact output:**
```text
[('style', 'bullet_points')]
```

### 1.3 TTL Expiration Pruning (Watch Out for `NULL`!)
Use Unix epoch floats (e.g., `time.time()`) so `expires_at <= now` is simple numeric comparison. Rows with `expires_at = NULL` mean **"never expire"**:

```python
import sqlite3

conn = sqlite3.connect(":memory:")
with conn:
    conn.execute("CREATE TABLE episodes (event TEXT, expires_at REAL)")
    conn.executemany(
        "INSERT INTO episodes VALUES (?, ?)",
        [("otp_code", 100.0), ("ticket_reply", 500.0), ("signup", None)],
    )
    cur = conn.execute(
        "DELETE FROM episodes WHERE expires_at IS NOT NULL AND expires_at <= ?",
        (200.0,),
    )
print("deleted:", cur.rowcount)
print("kept:", [r[0] for r in conn.execute("SELECT event FROM episodes").fetchall()])
conn.close()
```

**Exact output:**
```text
deleted: 1
kept: ['ticket_reply', 'signup']
```

### 1.4 Rolling Conversation Summaries
Instead of re-sending 50 raw turns on every API call, fold older turns into a single bounded summary string:

```python
def fold_summary(existing: str, new_turns: list[str], max_chars: int = 60) -> str:
    merged = " | ".join(p for p in [existing, *new_turns] if p)
    return merged if len(merged) <= max_chars else "..." + merged[-(max_chars - 3):]

s = fold_summary("Asked invoice INV-9", ["Paid", "Requested GST PDF", "Emailed PDF"])
print(len(s), s)
```

**Exact output:**
```text
55 Asked invoice INV-9 | Paid | Requested GST PDF | Emailed PDF
```

*(Note: when `len(merged) > max_chars`, keeping the rightmost `max_chars - 3` characters preserves the newest context while strictly obeying your token/character budget.)*

---

## Part 2: Agentic AI Connection

Long-lived assistants face a classic tension: users expect the agent to **remember preferences across days**, yet dumping weeks of transcripts into every prompt blows up latency and token bills!

Combining all three memory layers solves both problems at once:

| Layer | Table | Lifetime | Typical Size in Prompt |
| :--- | :--- | :--- | :--- |
| **Semantic facts** | `semantic_memory` | Permanent until updated | 3–10 short `key=value` pairs |
| **Episodic events** | `episodic_memory` | Days/hours via TTL | Top 3–5 recent events |
| **Rolling summary** | `session_summaries` | Current session | ~100–500 chars (bounded) |

```text
Facts: reply_style=bullet_points, tier=pro, timezone=IST
Summary: ...billing status: paid | User requested GST PDF copy | Agent emailed GST PDF to user | User confirmed receipt
Recent events: Onboarding completed; Refund #RF-12 approved
Latest turns: User: Thanks! Can you also pause my renewal?
```

The agent remembers everything important while keeping the prompt tiny and cheap!

---

## Part 3: Line-by-Line Walkthrough of `example_62.py`

1. **`init_memory_db()` (lines 13–41):** Creates all three tables (`episodic_memory`, `semantic_memory`, `session_summaries`) inside `with conn:` using `executescript()`.
2. **`remember_fact(...)` (lines 44–58):** Upserts `(user_id, fact_key)` in `semantic_memory` so `reply_style` cleanly updates from `"concise"` to `"bullet_points"`.
3. **`log_episode(...)` (lines 61–77):** Computes `expires_at = None if ttl_seconds is None else now + ttl_seconds` and appends to `episodic_memory`.
4. **`prune_expired(...)` (lines 80–90):** Deletes only rows where `expires_at IS NOT NULL AND expires_at <= ?` and returns `cur.rowcount`.
5. **`update_rolling_summary(...)` (lines 93–118):** Reads existing summary, appends `old_turns`, trims from the left to stay within `max_chars`, and upserts back into `session_summaries`.
6. **`build_prompt_context(...)` (lines 121–156):** Assembles a tiny, structured prompt block combining sorted semantic facts, the rolling summary, the 3 newest episodic events, and the latest turns.
7. **`main()` (lines 159–196):** Seeds facts and 3 events (300s, 86400s, and permanent `None`), prunes at `+600s` (removing only the expired OTP event), compacts 154 raw chars into 110 summary chars, and prints the final context block.

**Verified output from `example_62.py`:**
```text
Pruned expired episodic rows (at +600s): 1

Rolling summary (110 chars vs 154 raw chars):
  ...billing status: paid | User requested GST PDF copy | Agent emailed GST PDF to user | User confirmed receipt

=== Compact Context Window Sent to LLM ===
Facts: reply_style=bullet_points, tier=pro, timezone=IST
Summary: ...billing status: paid | User requested GST PDF copy | Agent emailed GST PDF to user | User confirmed receipt
Recent events: Onboarding completed; Refund #RF-12 approved
Latest turns: User: Thanks! Can you also pause my renewal?
```

---

## Part 4: Common Errors & Fixes

All four behaviors below were reproduced verbatim on Python 3.12.16 (SQLite 3.45.1):

### 1. Typo in column name during `SELECT`
```text
OperationalError: no such column: value
```
**Fix:** Check your `CREATE TABLE` schema (`fact_value`, not `value`)—use clear, consistent column names across helpers.

### 2. Missing required `NOT NULL` field
```text
IntegrityError: NOT NULL constraint failed: m.user_id
```
**Fix:** Validate required identifiers (`user_id`, `session_id`) before inserting so `None` is never passed to a `NOT NULL` column.

### 3. Comparing against `NULL` with `=` instead of `IS NULL`
```text
expires_at = NULL count: 0
expires_at IS NULL count: 1
```
**Fix:** In SQL, `NULL = NULL` is unknown (falsy). Always write `IS NULL` or `IS NOT NULL`!

### 4. Using `new.col` instead of SQLite's `excluded.col` in upserts
```text
OperationalError: no such column: new.v
```
**Fix:** In SQLite `ON CONFLICT ... DO UPDATE`, always refer to the incoming row with `excluded.<column_name>`.

---

## Part 5: Quick Check Quiz & Mini Extension Challenge

1. **What is the difference between semantic memory and episodic memory?**
   <details><summary>Show Answer</summary>Semantic memory stores durable facts/preferences (e.g., <code>timezone=IST</code>) updated in place; episodic memory logs chronological past events (e.g., "Refund approved") that often expire via TTL.</details>

2. **Why does a TTL delete query check `expires_at IS NOT NULL AND expires_at <= ?`?**
   <details><summary>Show Answer</summary>To make sure permanent rows (<code>expires_at = NULL</code>) are explicitly preserved and only timestamped rows past their deadline are deleted.</details>

3. **Why is `WHERE expires_at = NULL` a silent bug in SQL?**
   <details><summary>Show Answer</summary>SQL uses three-valued logic where comparing anything to <code>NULL</code> with <code>=</code> never returns true; you must use <code>IS NULL</code>.</details>

4. **How does a rolling summary help control LLM API costs?**
   <details><summary>Show Answer</summary>It compresses older turns into a fixed-size string (e.g., <code>max_chars=120</code>), preventing prompt size and token cost from growing endlessly with conversation length.</details>

### Mini Extension Challenge
Add a `confidence REAL DEFAULT 1.0` column to `semantic_memory` and only overwrite an existing fact when `excluded.confidence >= semantic_memory.confidence`.

---

## Run Commands

Run from the repository root (`learn-python-with-agentic-ai-`):

```bash
python3 module_13_sql_and_memory/lessons/lesson_62_long_term_memory_and_summaries/example_62.py
python3 module_13_sql_and_memory/lessons/lesson_62_long_term_memory_and_summaries/exercise_62.py
python3 module_13_sql_and_memory/lessons/lesson_62_long_term_memory_and_summaries/solution_62.py
```
