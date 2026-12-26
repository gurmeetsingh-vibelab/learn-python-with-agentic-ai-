# Mini-Project 02: Prompt Template Builder & Input Cleaner

A small, top-to-bottom Python script that combines every skill from **Module 02 (Lessons 06–10)** into a practical Agentic AI prompt preprocessor.

> **Zero-Forward-Reference Note:** `prompt_builder.py` uses **only** Modules 01–02 concepts (no `def`, `if`, `for`, `while`, lists, dicts, `try`, `import`, or type hints). The helper test runner `check_project.py` uses `subprocess` and `if` strictly for automated grading.

---

## Files

- `prompt_builder.py` — Interactive prompt cleaner, template assembler, and token/cost estimator.
- `check_project.py` — Automated verification runner feeding sample stdin and checking 8 output assertions.

---

## What It Does

1. Prints a clean divider banner using string repetition (`"=" * 52`).
2. Reads four values using `input()`:
   - Agent name
   - Customer email
   - Support ticket message
   - Maximum message character budget (`int(input(...))`)
3. Normalizes messy inputs with chained string methods (`.strip()`, `.title()`, `.lower()`, `.replace()`), keeping raw inputs untouched.
4. Counts case-insensitive occurrences of `"error"` using `.lower().count("error")`.
5. Truncates oversized messages safely using slicing (`clean_message[:max_chars]`).
6. Assembles a multi-part `SYSTEM:` + `USER:` prompt using an f-string with literal JSON braces (`{{ }}`).
7. Prints an inspection summary using `!r`, character counts with `:,`, approximate token count (`len // 4`), and estimated input cost (`:.6f`) in an aligned table.

---

## Run Commands

### Run interactively
```bash
python3 module_02_text_and_prompts/project_prompt_builder/prompt_builder.py
```

### Run with piped sample input
```bash
printf "  billing triage bot  \n  Alice.PATEL@Example.COM  \n  Error 503 during checkout!!  Please check this error ASAP so customers can pay.  \n45\n" | python3 module_02_text_and_prompts/project_prompt_builder/prompt_builder.py
```

### Run the automated check
```bash
python3 module_02_text_and_prompts/project_prompt_builder/check_project.py
```

---

## Optional Extension Challenges (Using Only Modules 01–02!)

1. Add a `"ticket_code"` field to the JSON template containing the first 4 characters of `clean_email` uppercased (`.upper()[:4]`).
2. Also count mentions of `"urgent"` and display it right below `'error' count`.
3. Add a `Model` row to the bottom telemetry table aligned with `<14` and `>10`.
