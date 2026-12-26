# Lesson 33: Imports, Modules & Environments

**Lesson Goal:** Organize agent code across multiple `.py` files with `import`, guard direct execution with `if __name__ == "__main__":`, isolate packages with `venv`/`pip`, and read secrets safely with `os.environ.get()`.  
**Estimated Time:** 25–30 minutes  
**Prerequisites:** Modules 01–06 (functions, dicts, `json`, f-strings, conditionals, loops)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **Module** | Any `.py` file containing reusable functions or constants. | A labeled toolbox you pull into a project. | `import helper_config` |
| `from x import y` | Imports one specific item directly into your script. | Grabbing just the wrench instead of the whole box. | `from helper_config import mask_secret` |
| **Alias (`as`)** | Gives an imported module or function a shorter/clearer local name. | Putting a nickname tab on a folder. | `from json import dumps as to_json` |
| `__name__` | Built-in variable set to `"__main__"` when a file is run directly, or its module name when imported. | A name badge saying "Driver" vs. "Passenger". | `if __name__ == "__main__":` |
| **Virtual environment (`venv`)** | An isolated folder holding one project's Python packages. | Separate kitchens so ingredients don't clash. | `python3 -m venv .venv` |
| `pip` | Python's package installer used inside a `venv`. | The supply truck delivering approved libraries. | `pip install httpx` |
| `os.environ` | Dictionary-like mapping of environment variables set by your OS/shell. | Sealed settings envelopes outside the code. | `os.environ.get("AGENT_MODEL", "mini")` |
| **`.env` file** | Local text file storing `KEY=value` secrets during development (**never commit it!**). | Sticky note kept in your desk drawer, not on a billboard. | `.env` listed inside `.gitignore` |
| **Secret masking** *(AI)* | Showing only a short prefix/suffix when logging API keys. | Showing `sk-...42` instead of the full password. | `f"{value[:3]}...{value[-2:]}"` |

---

## Part 1: Core Python — Step by Step

### 1.1 Three clean ways to import
```python
import json                              # keep the module prefix: json.dumps(...)
from math import sqrt                    # pull one function directly: sqrt(16)
from json import dumps as to_json        # rename locally: to_json({"ok": True})

print(json.dumps({"a": 1}), sqrt(16), to_json({"ok": True}))
```
Output:
```text
{"a": 1} 4.0 {"ok": true}
```
Use `import module` when you want clear origin labels (`helper_config.DEFAULT_MODEL`). Use `from module import name` for helpers you call repeatedly. Use `as` sparingly to avoid name clashes or shorten long names.

### 1.2 Why `if __name__ == "__main__":` matters
When Python imports `helper_config.py`, it runs all top-level lines in that file. Without a `__main__` guard, demo `print()` statements inside a helper module accidentally fire every time another file imports it!
```python
# Inside helper_config.py
if __name__ == "__main__":
    print("Only runs when executed directly!")
```
When run directly (`python3 helper_config.py`), `__name__` is `"__main__"`. When imported (`import helper_config`), `__name__` is `"helper_config"`, so the guarded block is skipped cleanly.

### 1.3 Virtual environments (`venv`) and `pip`
Real projects pin their dependencies in an isolated environment so upgrading a package for Project B never breaks Project A:
```bash
python3 -m venv .venv            # create isolated environment
source .venv/bin/activate        # macOS/Linux (.venv\Scripts\activate on Windows)
pip install -e .                 # install project dependencies
pip freeze > requirements.txt    # record exact installed versions
```
Always add `.venv/` to `.gitignore` so you never push thousands of library files to Git.

### 1.4 Reading environment variables safely with `os.environ.get()`
Hardcoding API keys in `.py` files leaks them the moment you commit to Git. Read them from the environment instead:
```python
import os

model = os.environ.get("AGENT_MODEL", "gpt-4o-mini")
api_key = os.environ.get("AGENT_API_KEY")
print(f"model={model}, key_present={api_key is not None}")
```
Output (when neither variable is set):
```text
model=gpt-4o-mini, key_present=False
```
Using `.get(name, default)` prevents crashes when an optional setting is missing.

---

## Part 2: Agentic AI Connection

Production agent repositories almost never live in one giant script. Teams split responsibilities into focused modules:

- `config.py` — constants, model defaults, and safe `os.environ.get()` secret loading.
- `tools.py` — pure, testable tool functions (file search, API calls, log readers).
- `agent.py` — orchestration loop that imports from `config.py` and `tools.py`.

And for secret hygiene:
1. Keep real keys in a local `.env` file (`AGENT_API_KEY=sk-...`) and add `.env` to `.gitignore`.
2. Commit a `.env.example` template with dummy placeholders (`AGENT_API_KEY=your_key_here`).
3. Mask secrets before printing telemetry:

```python
def mask_secret(value):
    if not value:
        return "<missing>"
    return f"{value[:3]}...{value[-2:]}"

print(mask_secret("sk-demo-987654321"))
```
Output:
```text
sk-...21
```

---

## Part 3: Line-by-Line Walkthrough of `example_33.py`

`example_33.py` pairs with its sibling module `helper_config.py` in the same folder:

1. **Imports (lines 3–7):** Demonstrates standard library import (`import os`), aliased import (`from json import dumps as to_json`), whole local module import (`import helper_config`), and selective local import (`from helper_config import build_runtime_config, mask_secret`).
2. **`show_env_demo()` (lines 10–28):** Saves any pre-existing `DEMO_AGENT_KEY`, sets a temporary fake value, reads it with `os.environ.get()`, shows the fallback `"dry-run"` for an unset variable, masks the secret before printing, and restores the original environment state cleanly.
3. **`show_config_snapshot()` (lines 31–35):** Calls `build_runtime_config(max_steps=4)` from `helper_config` and serializes the result using the `to_json` alias.
4. **`show_dotenv_reminder()` (lines 38–45):** Prints sample `.env` syntax with a reminder to list `.env` in `.gitignore`.
5. **`main()` & guard (lines 48–56):** Wraps execution inside `if __name__ == "__main__": main()`, so `example_33.py` itself can be safely imported without side effects.

### Exact Output of `example_33.py`

```text
=== Lesson 33: Agent Config & Module Loader ===
1) Plain module import : helper_config
2) Module constant     : gpt-4o-mini
3) Safe key preview    : sk-...42
4) Missing var fallback: dry-run

Runtime config JSON:
{
  "model": "gpt-4o-mini",
  "max_steps": 4,
  "timeout_seconds": 15,
  "api_key_loaded": false,
  "api_key_preview": "<missing>"
}

Example local .env contents (add .env to .gitignore!):
  AGENT_API_KEY=your_real_key_here
  AGENT_MODEL=gpt-4o-mini
```

---

## Part 4: Common Errors & Fixes

### 1. Importing a missing module or typo -> `ModuleNotFoundError`
```python
import nonexistent_agent_mod
```
Verbatim Python 3.12 error:
```text
ModuleNotFoundError: No module named 'nonexistent_agent_mod'
```
**Fix:** Check the filename spelling, verify the file sits in the same folder (or installed in the active `venv`), and activate your `.venv` before running.

### 2. Importing a name that does not exist inside a module -> `ImportError`
```python
from json import load_secret
```
Verbatim Python 3.12 error:
```text
ImportError: cannot import name 'load_secret' from 'json' (/opt/pyenv/versions/3.12.16/lib/python3.12/json/__init__.py)
```
**Fix:** Confirm the function/constant actually exists in the target module (for example, `json` defines `loads` and `dumps`, not `load_secret`).

### 3. Indexing `os.environ[...]` directly for an unset key -> `KeyError`
```python
import os
os.environ["MISSING_API_KEY_DEMO"]
```
Verbatim Python 3.12 error:
```text
KeyError: 'MISSING_API_KEY_DEMO'
```
**Fix:** Use `os.environ.get("MISSING_API_KEY_DEMO")` (returns `None` or your chosen fallback) and handle missing keys explicitly.

### 4. Calling the original name after aliasing with `as` -> `NameError`
```python
from json import dumps as to_json
dumps({})
```
Verbatim Python 3.12 error:
```text
NameError: name 'dumps' is not defined
```
**Fix:** After `from json import dumps as to_json`, only `to_json` exists in your namespace — call `to_json({})`.

---

## Part 5: Quick Check Quiz

1. When you run `python3 helper_config.py`, what is `__name__` inside `helper_config.py`? What is it when `example_33.py` imports `helper_config`?
2. Why should you prefer `os.environ.get("AGENT_API_KEY")` over `os.environ["AGENT_API_KEY"]`?
3. What happens if you forget to add `.env` to `.gitignore`?
4. When you write `from json import dumps as to_json`, why does `dumps({})` raise `NameError`?
5. What is the difference between `venv` and `pip`?

<details>
<summary><b>Click to reveal answers</b></summary>

1. `"__main__"` when executed directly; `"helper_config"` when imported by another script.
2. `.get()` returns `None` (or a safe default) instead of crashing immediately with `KeyError`, letting your agent print a helpful error or fall back to dry-run mode.
3. Your real API keys and secrets can be committed and pushed to Git history, exposing them to anyone with repo access (and potentially triggering surprise bills).
4. Aliasing with `as` binds the imported object *only* to the new name (`to_json`), not the original name (`dumps`).
5. `venv` creates an isolated directory for a project's Python environment, while `pip` installs and manages packages inside that environment.

</details>

### Mini Extension Challenge
Add a `validate_config(cfg)` helper function to `helper_config.py` that returns `True` only when `cfg["max_steps"] >= 1` and `cfg["timeout_seconds"] > 0`, and call it from `example_33.py`.

---

## Run Commands

```bash
python3 module_07_files_errors_and_safety/lessons/lesson_33_imports_modules_and_environments/helper_config.py
python3 module_07_files_errors_and_safety/lessons/lesson_33_imports_modules_and_environments/example_33.py
python3 module_07_files_errors_and_safety/lessons/lesson_33_imports_modules_and_environments/exercise_33.py
python3 module_07_files_errors_and_safety/lessons/lesson_33_imports_modules_and_environments/solution_33.py
```
