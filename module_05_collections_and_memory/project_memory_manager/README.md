# Project: Conversation Memory & Sliding-Window Manager

This small-medium Module 05 project brings together **every collection type from Module 05** in one ~90-line script — with **zero** `def`, `lambda`, `class`, `try`/`except`, `import`, type hints, comprehensions, or `if __name__ == "__main__"`.

---

## Architecture

```mermaid
flowchart TD
    RBAC["RBAC Permission Sets (dict of sets)"] --> Filter["Set Math: approved (&) & blocked (-)"]
    History["Nested Memory (list of dicts)"] --> Copy["working_history = history.copy()"]
    Copy --> Window["Pinned System Prompt + history[1:][-WINDOW_SIZE:]"]
    Filter --> Audit["Immutable Tuple Audit Log (step, tool, outcome)"]
    Sources["Visited Sources Set (deduplication)"] --> Audit
    History --> Telemetry["Role Counts & Priority Counts (dicts)"]
    Window --> Out["Readable Context Window + Audit + Telemetry"]
    Audit --> Out
    Telemetry --> Out
```

---

## Requirements Implemented

1. **RBAC Tool Filtering (`set`, `&`, `-`, `sorted()`):** Checks requested tools against the active role's allowed-tool set and separates approved vs. blocked calls.
2. **Nested Conversation Memory (list of dicts with `meta` dict & `tags` list):** Stores multi-turn agent state safely and uses `msg.get("meta") or {}` chaining so turns without metadata never crash.
3. **Pinned Sliding Window (`[working_history[0]] + working_history[1:][-WINDOW_SIZE:]`):** Always preserves the system prompt at index `0`, guards against the `-0:` trap when `WINDOW_SIZE == 0`, and copies with `.copy()` first so the full history stays intact.
4. **Source Deduplication (`set` + `.add()`):** Loads each unique runbook/status source once, skipping duplicate fetches automatically.
5. **Immutable Audit Log (list of `(step, tool, outcome)` tuples):** Appends tamper-proof records for every tool decision and source fetch, then prints them with tuple unpacking.
6. **Role & Priority Telemetry (flat dicts + `.get(k, 0) + 1`):** Summarizes how many turns belong to each role and priority level across the entire history.

---

## Run Commands

Run from the repository root:

```bash
# Run the memory manager script
python3 module_05_collections_and_memory/project_memory_manager/memory_manager.py

# Run automated AST + functional project checks
python3 module_05_collections_and_memory/project_memory_manager/check_project.py
```

---

## Extension Challenges

1. Switch `active_role` to `"viewer"` and `"admin"` and compare the approved vs. blocked tool lists and audit log entries.
2. Set `WINDOW_SIZE = 0` and verify that the pinned system prompt is kept alone (confirming your `-0:` guard works!).
3. Add a **manual priority sort** (using Lesson 26's nested `for` swap loop — still zero `lambda`!) that displays the top 3 highest-priority turns from `history`.
