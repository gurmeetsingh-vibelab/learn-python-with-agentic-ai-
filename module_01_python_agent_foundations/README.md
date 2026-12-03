# Module 01: Python Foundations & The Agent Loop

**Level:** Core Foundations  
**Prerequisites:** Python 3.11+ installed  
**Zero external packages required**

## What You Will Learn

Every AI agent—from a simple CLI helper to an enterprise LangGraph system—starts with three foundational Python skills:

1. **Variables, Types & Prompt Templates** ([Lesson 01](lessons/lesson_01_variables_prompts_and_state/notes_01.md))
   - Representing model parameters (`temperature`, `max_tokens`), agent identity, and dynamic prompts with f-strings.
2. **Control Flow & Deterministic Routing** ([Lesson 02](lessons/lesson_02_control_flow_and_agent_routing/notes_02.md))
   - Routing requests by intent/confidence (`if`/`elif`/`else`), scanning tool candidates (`for`), and enforcing `max_steps` loop safety (`while` / `break`).
3. **Functions & The Think-Act-Observe Loop** ([Lesson 03](lessons/lesson_03_functions_and_the_agent_loop/notes_03.md))
   - Packaging reasoning, tool execution, and observation steps into clean, testable functions with docstrings.

## Module Project

- **[CLI Support Ticket Triage Agent](project_cli_triage_agent/README.md)**
  - Build a multi-step triage agent that classifies incoming user tickets, runs diagnostic checks (account lookup, service status, billing check), enforces step limits, and decides whether to auto-resolve or escalate to a human engineer.
