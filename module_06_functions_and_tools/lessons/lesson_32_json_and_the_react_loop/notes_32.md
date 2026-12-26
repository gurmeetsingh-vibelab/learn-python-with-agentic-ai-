# Lesson 32: JSON & The ReAct Tool Loop

**Lesson Goal:** Load your first standard-library module (`import json`), decode and format JSON payloads (`json.loads()` / `json.dumps(indent=2)`), map JSON ↔ Python types accurately, and assemble a clean, bounded **Think–Act–Observe (ReAct)** agent loop!  
**Estimated Time:** 30 minutes  
**Prerequisites:** Lessons 27–31 (functions, tuple returns, pure state, Tool Registry, comprehensions), Module 04 (`while` step guards)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| `import json` | Loads Python's built-in JSON toolbox (no `pip install` needed). | Opening a built-in drawer of adapters. | `import json` |
| **JSON** | Text format used by LLMs and web APIs to exchange structured data. | A shipping manifest written in a universal language. | `'{"tool": "ping", "done": false}'` |
| `json.loads()` | Parses a JSON **string** into Python dicts/lists/bools/`None`. | Unpacking a shipping box onto your desk. | `data = json.loads(raw_json)` |
| `json.dumps()` | Converts a Python object back into a JSON **string** (`indent=2` pretty-prints). | Packing desk items back into a neat box. | `json.dumps(obs, indent=2)` |
| `true/false/null` | JSON equivalents of Python's `True`, `False`, and `None`. | Same meaning, different local spelling. | `{"ok": true, "error": null}` |
| **ReAct loop** *(AI)* | Repeated **Think → Act → Observe** cycle capped by `max_steps`. | Check symptom → look up manual → decide next step. | `while step < max_steps:` |

---

## Part 1: Core Python — Step by Step

### 1.1 Briefly introducing `import` (first time in the course!)
Python ships with hundreds of ready-made **standard-library modules**. Putting `import json` at the top of your file makes `json.loads()` and `json.dumps()` available — we will explore modules, `from ... import`, and virtual environments deeply in Lesson 33!

### 1.2 `json.loads()` and `json.dumps(indent=2)`
```python
import json

raw = '{"tool": "check_health", "dry_run": true, "error": null}'
payload = json.loads(raw)
print(payload["tool"], payload["dry_run"], payload["error"] is None)
print(json.dumps(payload, indent=2))
```
Output:
```text
check_health True True
{
  "tool": "check_health",
  "dry_run": true,
  "error": null
}
```

### 1.3 JSON ↔ Python type table

| JSON | Python | Example |
| :--- | :--- | :--- |
| `{ ... }` | `dict` | `{"tool": "ping"}` |
| `[ ... ]` | `list` | `["checkout", "billing"]` |
| `"text"` *(double quotes only!)* | `str` | `"503"` |
| `10`, `0.25` | `int`, `float` | `2`, `0.5` |
| `true` / `false` | `True` / `False` | `done: false` → `False` |
| `null` | `None` | `tool: null` → `None` |

*(Notice: Python `set` and `tuple` do not exist in JSON — tuples serialize as JSON lists `[...]`, and sets raise `TypeError` unless converted with `sorted()` or `list()` first.)*

---

## Part 2: Agentic AI Connection

Modern LLM agents speak **JSON** between the "brain" (model) and your Python code (executor):
1. **THINK:** The planner emits a JSON string describing its reasoning and chosen tool (`{"thought": "...", "tool": "check_health", "arg": "checkout", "done": false}`).
2. **ACT:** Your Python loop parses that JSON with `json.loads()`, looks up `TOOL_REGISTRY.get(tool_name)`, and executes the matching Python function safely.
3. **OBSERVE:** The tool's returned string is logged as an observation and fed into the next turn.
4. **STOP:** When `"done": true` arrives — **or** when `step == max_steps` — the bounded loop exits cleanly and saves the trace with `json.dumps(observations, indent=2)`!

*(In Lesson 37, you'll add `try`/`except json.JSONDecodeError` so malformed model JSON becomes a self-healing error observation instead of crashing.)*

---

## Part 3: Line-by-Line Walkthrough of `example_32.py`

1. **Lines 4–16:** Imports `json`, parses `sample_json` containing `false` and `null`, proves `type(parsed["healthy"]).__name__` is `bool` and `parsed["error"] is None`, then pretty-prints it with `json.dumps(parsed, indent=2)`.
2. **Lines 20–36:** Defines two pure tools (`check_health`, `lookup_runbook`) and registers them in `TOOL_REGISTRY`.
3. **Lines 39–47 (`parse_tool_call`):** Decodes a JSON string with `json.loads()` and returns a clean 4-tuple `(thought, tool, arg, is_done)`.
4. **Lines 51–55 (`planned_responses`):** Simulates 3 LLM turns — check health, pull runbook, then finalize with `"done": true` and `"tool": null`.
5. **Lines 58–80 (`while step < max_steps`):** Executes the bounded Think–Act–Observe loop:
   - Stops immediately with `break` when `is_done` is `True`.
   - Guards unknown tool names via `TOOL_REGISTRY.get(tool_name)`.
   - Appends structured dicts to `observations`.
6. **Lines 82–84:** Prints the final audit trail as valid, indented JSON.

### ReAct Loop Trace

| Step | Planner JSON Tool | `done`? | Action / Outcome |
| :---: | :--- | :---: | :--- |
| 1 | `check_health("checkout")` | `False` | `DEGRADED (503 timeout)` |
| 2 | `lookup_runbook("503")` | `False` | `RB-204: Roll back bad deploy and drain stuck pods.` |
| 3 | `None` | `True` | `FINAL: Apply RB-204 rollback.` (`break`) |

### Exact Output of `example_32.py`

```text
=== json.loads() ===
Python dict: {'service': 'checkout', 'healthy': False, 'retries': 2, 'error': None}
healthy type: bool | error is None: True

=== json.dumps(indent=2) ===
{
  "service": "checkout",
  "healthy": false,
  "retries": 2,
  "error": null
}

=== ReAct Loop Trace ===
Step 1 THINK  : Check checkout status first.
Step 1 ACT    : check_health('checkout')
Step 1 OBSERVE: DEGRADED (503 timeout)
Step 2 THINK  : 503 found; fetch runbook.
Step 2 ACT    : lookup_runbook('503')
Step 2 OBSERVE: RB-204: Roll back bad deploy and drain stuck pods.
Step 3 THINK  : Ready to advise operator.
Step 3 FINAL  : Apply RB-204 rollback.

=== Serialized Trace JSON ===
[
  {
    "step": 1,
    "tool": "check_health",
    "observation": "DEGRADED (503 timeout)"
  },
  {
    "step": 2,
    "tool": "lookup_runbook",
    "observation": "RB-204: Roll back bad deploy and drain stuck pods."
  }
]
```

---

## Part 4: Common Errors & Fixes

### 1. Using single quotes inside JSON
```python
import json
json.loads("{'tool': 'ping'}")
```
Error (Python 3.12):
```text
json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
```
**Fix:** JSON requires **double quotes** `"..."` around all keys and strings: `'{"tool": "ping"}'`.

### 2. Leaving a trailing comma in JSON
```python
import json
json.loads('{"tool": "ping",}')
```
Error (Python 3.12):
```text
json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 17 (char 16)
```
**Fix:** Remove the trailing comma after the last key-value pair: `'{"tool": "ping"}'`.

### 3. Writing Python `True`/`False`/`None` inside JSON
```python
import json
json.loads('{"done": True}')
```
Error (Python 3.12):
```text
json.decoder.JSONDecodeError: Expecting value: line 1 column 10 (char 9)
```
**Fix:** Use lowercase JSON keywords: `true`, `false`, and `null`.

### 4. Passing a Python `set` to `json.dumps()`
```python
import json
json.dumps({'check_health'})
```
Error (Python 3.12):
```text
TypeError: Object of type set is not JSON serializable
```
**Fix:** Convert sets to a list first: `json.dumps(sorted({'check_health'}))`.

---

## Part 5: Quick Check Quiz

1. What is the difference between `json.loads()` and `json.dumps()`?
2. What do JSON `true`, `false`, and `null` become after `json.loads()`?
3. Why are single quotes invalid inside a JSON payload?
4. What two exit conditions stop the ReAct loop in `example_32.py`?
5. How do you serialize a Python `set` of tool names to JSON?

<details>
<summary><b>Click to reveal answers</b></summary>

1. `json.loads()` **loads** a JSON string into Python objects; `json.dumps()` **dumps** Python objects into a JSON string.
2. `True`, `False`, and `None`.
3. The JSON standard strictly requires double quotes (`"`) for all strings and object keys.
4. Reaching `"done": true` (`break`) or exhausting `max_steps` / planned responses.
5. Convert it to a list first, e.g. `json.dumps(sorted(tool_set))`.

</details>

### Mini Extension Challenge
Add a 4th fake response in `planned_responses` *before* the `"done": true` entry that calls an unregistered tool `"restart_db"`, and observe how the ReAct loop records the `ERROR:` observation without crashing!

---

## Run Commands

```bash
python3 module_06_functions_and_tools/lessons/lesson_32_json_and_the_react_loop/example_32.py
python3 module_06_functions_and_tools/lessons/lesson_32_json_and_the_react_loop/exercise_32.py
python3 module_06_functions_and_tools/lessons/lesson_32_json_and_the_react_loop/solution_32.py
```
