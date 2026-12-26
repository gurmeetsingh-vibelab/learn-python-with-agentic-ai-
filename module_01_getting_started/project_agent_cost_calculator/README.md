# Mini-Project: Agent Startup & Token Cost Calculator

Bring together everything from **Module 01 (Lessons 01–05)** in one clean, ~30-line script that runs strictly from top to bottom.

## What It Does

1. Prints a clean **Agent Startup Banner** (Lesson 01).
2. Stores model name and pricing rules as `ALL_CAPS` constants (Lesson 02).
3. Tracks `last_error = None` and `strict_mode = True` using core data types (Lesson 03).
4. Prompts the user for:
   - Agent name (`str`)
   - Prompt character count (`int`)
   - Expected reply character count (`int`)
   - Planned runs per day (`int`)
5. Converts inputs safely using `int()`, estimates input and output tokens with `// 4`, computes per-run and daily cost with `/`, `*`, `+`, and rounds cleanly with `round()` (Lessons 04 & 05).
6. Prints a readable **Cost Receipt** with `has_prompt_tokens` (`bool`), `last_error`, and `type()`-safe values.

## Files

- `cost_calculator.py` — the complete, pure Module 01 script (zero `def`, `if`, loops, imports, or f-strings!).
- `check_project.py` — automated checker that pipes sample inputs into `cost_calculator.py` and verifies the printed receipt.

## How to Run

### Run interactively
```bash
python3 module_01_getting_started/project_agent_cost_calculator/cost_calculator.py
```

### Run with piped sample inputs
```bash
printf "TriageBot\n1200\n400\n100\n" | python3 module_01_getting_started/project_agent_cost_calculator/cost_calculator.py
```

### Run the automated check
```bash
python3 module_01_getting_started/project_agent_cost_calculator/check_project.py
```

## Sample Output

With inputs `TriageBot`, `1200`, `400`, `100`:
- Input tokens: `1200 // 4 = 300`
- Output tokens: `400 // 4 = 100`
- Total tokens: `400`
- Input cost: `(300 / 1000) * 0.0025 = 0.00075`
- Output cost: `(100 / 1000) * 0.01 = 0.001`
- Cost per run: `0.00175`
- Daily cost (100 runs): `0.175`

## Optional Extension Challenges

1. Ask the user for a custom `daily_budget` (`float`) and print `budget_remaining = round(daily_budget - daily_cost, 4)`.
2. Also display the leftover characters for both prompt and reply using `% 4`.
3. Add a preview line showing exponential retry wait for 3 retries (`2 ** 3`).
