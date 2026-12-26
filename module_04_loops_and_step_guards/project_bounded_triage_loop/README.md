# Project: Interactive Bounded Triage Loop

This small Module 04 project brings together every concept from Phase 1 (Modules 01–04) in one ~70-line script — with **zero** `def`, lists, tuples, dicts, sets, `try`/`except`, `import`, type hints, or `if __name__ == "__main__"`.

---

## Architecture

```mermaid
flowchart TD
    Start["Start Session (accumulators = 0, trace = '')"] --> Prompt["Read ticket text"]
    Prompt --> Quit{"'q' or 'quit'?"}
    Quit -- Yes --> Report["Print Trace Report & Summary"]
    Quit -- No --> Blank{"Blank?"}
    Blank -- Yes --> Warn1["Warn & continue"] --> Prompt
    Blank -- No --> Steps["Validate max_steps (1-5) with .isdigit()"]
    Steps --> Route["Classify ticket (critical / billing / auth / general)"]
    Route --> Loop["while step < max_steps: step += 1"]
    Loop --> Resolved{"step >= needed_steps?"}
    Resolved -- Yes --> Break["Mark RESOLVED & break"] --> Prompt
    Resolved -- No --> Continue["Log investigating..."] --> Loop
    Loop -- "Exhausted (else:)" --> Escalate["Mark ESCALATED"] --> Prompt
```

---

## Requirements Implemented

1. **Interactive Session Loop (`while True:`):** Keeps accepting support tickets until the operator types `'q'` or `'quit'` (case-insensitive).
2. **Input Validation (`continue` & `.isdigit()`):** Rejects blank/whitespace tickets and rejects non-numeric or out-of-range `max_steps` (`1`–`5`) without crashing.
3. **Deterministic Classification (`if`/`elif`/`else`):**
   - `critical` (`503`, `outage`, `down`) — needs 3 steps
   - `billing` (`invoice`, `refund`, `billing`) — needs 2 steps
   - `auth` (`login`, `password`, `auth`) — needs 2 steps
   - `general` (everything else) — needs 1 step
4. **Bounded Retry Loop (`while ... else` + `break`):** Enforces `max_steps`, resolves early on `break`, and escalates in `else:` if `max_steps` is exhausted.
5. **Accumulators & Trace Report:** Tracks `total_tickets`, `resolved_count`, `escalated_count`, `total_steps_used`, and a multi-line `session_trace` string.

---

## Run Commands

Run from the repository root:

```bash
# Run interactively (type 'q' or 'quit' when finished)
python3 module_04_loops_and_step_guards/project_bounded_triage_loop/bounded_triage.py

# Run automated project checks
python3 module_04_loops_and_step_guards/project_bounded_triage_loop/check_project.py
```

---

## Extension Challenges

1. Add a **cost per step** (`STEP_COST = 0.015`) accumulator and print total estimated session cost in the summary.
2. Add a **hard session budget** (`SESSION_MAX_STEPS = 10`) that automatically closes the loop if total steps hit the cap.
3. Reject tickets shorter than 5 characters with a helpful warning message.
