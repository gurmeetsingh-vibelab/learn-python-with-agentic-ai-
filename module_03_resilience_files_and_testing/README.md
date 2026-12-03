# Module 03: Files, Exceptions, Logging & Agent Testing

**Level:** Intermediate  
**Prerequisites:** Modules 01 and 02  
**Zero external packages required**

## What You Will Learn

Agents in production interact with the real world—files, APIs, and databases—which means things **will** fail, paths **can** be unsafe, and behavior **must** be logged and tested:

1. **`pathlib`, File I/O & Workspace Sandboxing** ([Lesson 07](lessons/lesson_07_pathlib_files_and_sandboxing/notes_07.md))
   - Reading/writing files safely with `with open(...)` and `pathlib.Path`, plus preventing `../` path-traversal attacks.
2. **Exceptions, Retries & Tool-Failure Recovery** ([Lesson 08](lessons/lesson_08_exceptions_retries_and_recovery/notes_08.md))
   - Handling runtime errors (`try`/`except`/`else`/`finally`), retrying transient failures, and returning structured error observations to the agent.
3. **Structured Logging, Audit Trails & Unit Testing** ([Lesson 09](lessons/lesson_09_structured_logging_and_unit_testing/notes_09.md))
   - Writing JSON audit logs (`logging`) and testing agent loops deterministically with `unittest` and fake tools.

## Module Project

- **[Self-Healing File-Ops & Log-Analysis Agent](project_resilient_log_agent/README.md)**
  - Build a log-analysis agent that reads files strictly inside a sandboxed directory, retries transient reader errors, appends JSONL audit events, and survives missing/malformed files without crashing.
