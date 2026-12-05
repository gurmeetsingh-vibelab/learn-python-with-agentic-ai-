# Module 02 Project: Tool-Dispatching Agent with Working Memory & Token Budgeter

## 1. Problem Statement & What We Are Building
When an LLM operates as an incident-response agent, it emits raw JSON tool requests and accumulates tool observations across multiple turns. Without deterministic guardrails, a single malformed JSON string can crash the runtime, an untrusted prompt can trigger restricted production actions (`restart_service`), duplicate tool calls can loop forever, and growing message history can overflow the model's token limit.

In this project, you build a **Tool-Dispatching Agent Runtime** combining all core Python data structures from Lessons 04–06:
- **Sliding & Budgeted Working Memory (Lessons 04 & 06):** Pins `messages[0]` (the system prompt) and packs as many most-recent messages as fit within `max_tokens` (`trim_messages_to_budget`).
- **Dynamic Tool Registry & RBAC Guard (Lesson 05):** Maps tool names to first-class Python functions (`dict[str, Callable]`), enforces role permissions (`set[str]`), and deduplicates repeated calls (`seen_calls`).
- **JSON Payload Dispatcher & Immutable Audit Trail (Lessons 04 & 06):** Parses untrusted JSON safely (`try / except json.JSONDecodeError`), validates schema (`isinstance(payload, dict)`), and appends immutable `(step, tool_name, status)` tuples to `audit_log`.

---

## 2. Architecture & Step-by-Step Execution Flow

```text
Incoming Raw JSON Tool Call (from LLM)
   │
   ▼
[1. Parse & Schema Validation] ──▶ json.loads() + isinstance(dict) + "tool" & "args" checks
   │   ├── invalid JSON  ──▶ audit_log: (step, "<invalid_json>", "error_json")
   │   └── bad schema    ──▶ audit_log: (step, "<missing_tool>" | tool, "error_schema" | "error_args")
   ▼
[2. Registry & RBAC Gates]
   │   ├── not in registry      ──▶ audit_log: (step, tool, "error_unknown_tool")
   │   └── not in allowed_tools ──▶ audit_log: (step, tool, "denied_rbac")
   ▼
[3. Canonical Deduplication] ──▶ json.dumps({"tool": tool, "args": args}, sort_keys=True)
   │   └── in seen_calls ──▶ audit_log: (step, tool, "skipped_duplicate")
   ▼
[4. Execute Tool & Append Audit Tuple] ──▶ registry[tool](args) -> {"role": "tool", "content": ...}
   │
   ▼
[5. Budget-Aware Context Trimmer] ──▶ trim_messages_to_budget(messages, max_tokens=55)
   └── Keep messages[0] (system) pinned + newest messages fitting remaining token budget
```

---

## 3. Tools, Security Gates & Budgeting Rules

### Built-In Tools (`build_tool_registry`)
| Tool Name | Expected `args` | Returns (Observation String) |
| :--- | :--- | :--- |
| `search_runbook` | `{"topic": "<keyword>"}` | Runbook guidance string for the given topic |
| `query_metrics` | `{"service": "<name>"}` | Service latency (`p99=420ms`) and `error_rate=4.2%` |
| `restart_service` | `{"service": "<name>"}` | High-risk action restarting the target service (restricted from analyst role) |

### Dispatch Gates & Audit Statuses (`execute_json_tool_call`)
| Gate / Condition | Audit Status | Tool Message Returned |
| :--- | :--- | :--- |
| Malformed JSON (`JSONDecodeError`) | `error_json` | `ERROR: Malformed JSON tool call (...)` |
| Non-dict JSON or missing `"tool"` key | `error_schema` | `ERROR: JSON payload must contain 'tool' key` |
| `"args"` is not a JSON object (`dict`) | `error_args` | `ERROR: 'args' must be a JSON object` |
| `tool_name not in registry` | `error_unknown_tool` | `ERROR: Unknown tool '<name>'` |
| `tool_name not in allowed_tools` | `denied_rbac` | `DENIED: Tool '<name>' not permitted for role` |
| `canonical_key in seen_calls` | `skipped_duplicate` | `SKIPPED: Duplicate call to '<name>'` |
| All gates pass | `ok` | Output string from `registry[tool_name](args)` |

### Context Budgeting Rules (`trim_messages_to_budget`)
1. Always pin `messages[0]` (the `system` message) first.
2. Walk backward through `messages[1:]` (`reversed(...)`) so the newest turns get priority.
3. Stop as soon as the next message would exceed `remaining_budget`, then `.reverse()` the selected recent messages back into chronological order.

---

## 4. Expected Outcome (Sample Run)

Running `dispatcher.py` simulates 5 model tool calls for an `analyst` role (`allowed_tools = {"search_runbook", "query_metrics"}`) and trims the 7-message history to a 55-token budget:

```text
=== AUDIT TRAIL (IMMUTABLE TUPLES) ===
  (1, 'query_metrics', 'ok')
  (2, 'query_metrics', 'skipped_duplicate')
  (3, 'restart_service', 'denied_rbac')
  (4, 'search_runbook', 'ok')
  (5, '<invalid_json>', 'error_json')

=== BUDGETED CONTEXT (3/7 messages kept) ===
  [system] You are an Incident Analyst Agent.
  [tool] Runbook guidance for 'latency': check connection pool & retry backoff.
  [tool] ERROR: Malformed JSON tool call (Expecting property name enclosed in double quotes)
```

---

## 5. How to Run & Verify

### Run the Dispatcher Demo
```bash
python module_02_data_structures_and_tool_memory/project_memory_and_tool_dispatcher/dispatcher.py
```

### Run the Automated Unit Tests (5 test cases)
```bash
python -m unittest discover -s module_02_data_structures_and_tool_memory/project_memory_and_tool_dispatcher -p "test_*.py" -v
```
The test suite verifies:
1. Valid tool calls execute (`ok`) and identical repeats are deduplicated (`skipped_duplicate`).
2. Restricted tools (`restart_service`) are blocked by RBAC (`denied_rbac`).
3. Malformed JSON payloads return a safe error message without crashing (`error_json`).
4. Unknown/hallucinated tools (`drop_db`) are caught safely (`error_unknown_tool`).
5. `trim_messages_to_budget` keeps the `system` prompt pinned and packs the newest messages within `max_tokens`.

---

## 6. Extension Challenges (Try After Passing Tests)
1. Add a read-only `list_incidents` tool to `build_tool_registry()` and grant it to `analyst_allowed`.
2. Update `trim_messages_to_budget` to return a tuple `(trimmed_messages, tokens_used)` or log how many older messages were dropped.
3. Add a unit test in `test_dispatcher.py` verifying that `{"tool": "query_metrics", "args": "not-a-dict"}` records `"error_args"` in the audit log.
