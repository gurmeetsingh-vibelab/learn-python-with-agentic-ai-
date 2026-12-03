# Module 02: Data Structures, Tool Registries & Agent Memory

**Level:** Core Foundations -> Early Intermediate  
**Prerequisites:** Module 01

## What You Will Learn

Real AI agents do not just pass single strings around—they manage structured **conversation buffers**, **tool registries**, **JSON tool-call payloads**, and **token budgets**:

1. **Lists, Tuples & Sliding Conversation History** ([Lesson 04](lessons/lesson_04_lists_tuples_and_conversation_history/notes_04.md))
   - Managing ordered message buffers (`list`), pinning the system prompt, and keeping immutable audit events (`tuple`).
2. **Dictionaries, Sets & Dynamic Tool Registries** ([Lesson 05](lessons/lesson_05_dicts_sets_and_tool_registries/notes_05.md))
   - Registering tools dynamically (`dict`), enforcing RBAC allowed-tool permissions (`set`), and deduplicating tool targets.
3. **Comprehensions, JSON & Context-Window Budgeting** ([Lesson 06](lessons/lesson_06_comprehensions_json_and_context_windows/notes_06.md))
   - Filtering/transforming observations with comprehensions, parsing LLM JSON tool-calls (`json`), and pruning old messages to fit token limits.

## Module Project

- **[Tool-Dispatching Agent with Working Memory & Token Budgeter](project_memory_and_tool_dispatcher/README.md)**
  - Build a dispatcher agent that parses JSON tool calls, checks RBAC tool permissions via `set`, executes registered Python callables, maintains a sliding working memory within a strict token budget, and records an immutable step audit log.
