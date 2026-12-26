# Module 08 — Debugging, Logging & Testing

Welcome to **Module 08**, the final module of Phase 2 (Data Structures, Functions & Real Engineering). So far, you have built variables, strings, decisions, loops, collections, ReAct tool loops, sandboxed file tools, and retry logic. Now you will make your agents **observable, diagnosable, and proven reliable offline** using Python's built-in debugging, `logging`, `unittest`, and `unittest.mock` tools.

---

## Learning Goals

By the end of this module, you will be able to:

1. Read Python tracebacks calmly from bottom to top and diagnose the 8 classic errors (`SyntaxError`, `IndentationError`, `NameError`, `TypeError`, `ValueError`, `KeyError`, `IndexError`, `AttributeError`).
2. Use a systematic debugging checklist (`repr()`, `assert`, and binary search) to isolate malformed LLM tool JSON and runaway agent loops.
3. Replace ad-hoc `print()` calls with structured `logging` (`DEBUG`–`CRITICAL`, `getLogger`, `StreamHandler`, `FileHandler`, and custom JSON Lines formatters).
4. Write automated regression tests with `unittest.TestCase`, `setUp`, `addCleanup`, `assertEqual`, `assertTrue`/`assertFalse`, `assertIn`, and `assertRaises`.
5. Test agent loops, retry recovery, and error paths deterministically offline with zero API cost using dependency injection, fake callables, `Mock`, `side_effect`, and `patch`.

---

## Prerequisites

- **Modules 01–07** completed (variables, strings, control flow, loops, collections, functions, `json`, `pathlib.Path`, `tempfile`, sandboxing, `try`/`except`/`raise`, custom exceptions, retries).
- **Minimal Class Preview:** Full object-oriented programming (OOP) begins in Module 09. Lessons 39–41 introduce only the minimal `class` syntax needed for `logging.Formatter` and `unittest.TestCase`.
- **Clean Repo Rule:** Every logging/file demo and test uses `tempfile.TemporaryDirectory()` so zero leftover log files clutter the repository.

---

## Lessons

| Lesson | Folder | Core Python Concepts | Agentic AI Tie-In |
| :---: | :--- | :--- | :--- |
| **38** | [`lessons/lesson_38_reading_tracebacks_and_debugging`](lessons/lesson_38_reading_tracebacks_and_debugging/notes_38.md) | Reading tracebacks bottom-to-top, 8 classic errors, `repr()`, `assert`, binary search | Diagnosing malformed LLM tool JSON & runaway loops |
| **39** | [`lessons/lesson_39_structured_logging`](lessons/lesson_39_structured_logging/notes_39.md) | `logging`, levels, `getLogger`, `StreamHandler`, `FileHandler`, JSON formatter | Searchable `.jsonl` trace logs for every agent step & tool call |
| **40** | [`lessons/lesson_40_unit_testing_with_unittest`](lessons/lesson_40_unit_testing_with_unittest/notes_40.md) | `assert`, `unittest.TestCase`, `setUp`, `assertEqual`, `assertTrue`/`False`, `assertIn`, `assertRaises` | Automated regression tests for routing, sandboxing & `max_steps` |
| **41** | [`lessons/lesson_41_mocking_and_deterministic_tests`](lessons/lesson_41_mocking_and_deterministic_tests/notes_41.md) | Dependency injection, fake callables, `unittest.mock.Mock`, `patch`, `side_effect` | Testing agents deterministically offline with zero API cost |

---

## Module Project

- **[`project_tested_log_agent/`](project_tested_log_agent/README.md)** — *Tested & JSON-Logged File-Ops Agent Suite*
  - Sandboxed ReAct file-ops agent (`read_log`, `count_errors`, `write_report`, `finish`) with retry recovery and structured JSONL audit logging.
  - Full 9-test `unittest` suite covering happy path, sandbox escape, retry recovery, retry exhaustion, malformed JSON payloads, `max_steps` ceiling, JSONL log schema integrity, and mocked/patched offline LLM decisions.

---

## Run Commands

Run these from the repository root (`learn-python-with-agentic-ai-`):

### Lesson 38 — Reading Tracebacks & Debugging
```bash
python3 module_08_debugging_logging_and_tests/lessons/lesson_38_reading_tracebacks_and_debugging/example_38.py
python3 module_08_debugging_logging_and_tests/lessons/lesson_38_reading_tracebacks_and_debugging/exercise_38.py
python3 module_08_debugging_logging_and_tests/lessons/lesson_38_reading_tracebacks_and_debugging/solution_38.py
```

### Lesson 39 — Structured Logging
```bash
python3 module_08_debugging_logging_and_tests/lessons/lesson_39_structured_logging/example_39.py
python3 module_08_debugging_logging_and_tests/lessons/lesson_39_structured_logging/exercise_39.py
python3 module_08_debugging_logging_and_tests/lessons/lesson_39_structured_logging/solution_39.py
```

### Lesson 40 — Unit Testing with `unittest`
```bash
python3 module_08_debugging_logging_and_tests/lessons/lesson_40_unit_testing_with_unittest/example_40.py
python3 -m unittest -v module_08_debugging_logging_and_tests/lessons/lesson_40_unit_testing_with_unittest/example_40.py
python3 module_08_debugging_logging_and_tests/lessons/lesson_40_unit_testing_with_unittest/exercise_40.py
python3 module_08_debugging_logging_and_tests/lessons/lesson_40_unit_testing_with_unittest/solution_40.py
```

### Lesson 41 — Mocking & Deterministic Tests
```bash
python3 module_08_debugging_logging_and_tests/lessons/lesson_41_mocking_and_deterministic_tests/example_41.py
python3 -m unittest -v module_08_debugging_logging_and_tests/lessons/lesson_41_mocking_and_deterministic_tests/example_41.py
python3 module_08_debugging_logging_and_tests/lessons/lesson_41_mocking_and_deterministic_tests/exercise_41.py
python3 module_08_debugging_logging_and_tests/lessons/lesson_41_mocking_and_deterministic_tests/solution_41.py
```

### Module Project — Tested & JSON-Logged File-Ops Agent Suite
```bash
python3 module_08_debugging_logging_and_tests/project_tested_log_agent/log_ops_agent.py
python3 -m unittest discover -s module_08_debugging_logging_and_tests/project_tested_log_agent -p "test_*.py" -v
```
