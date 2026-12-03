# Module 03 Project: Self-Healing File-Ops & Log-Analysis Agent

## Goal
Build an Ops Log-Analysis Agent that demonstrates production resilience:
1. **Workspace Sandboxing (`pathlib.Path.resolve().is_relative_to()`):** Safely reads log files inside a designated folder and blocks `../` path-traversal attempts.
2. **Retry & Error Recovery (`try`/`except`):** Retries transient `TimeoutError` / `OSError` reads up to `max_retries` and converts permanent failures (missing file, blocked path) into structured error observations instead of crashing.
3. **JSONL Audit Trail:** Records every step (`step`, `action`, `target`, `status`, `detail`) to an audit `.jsonl` file.
4. **Automated `unittest` Suite:** Verifies normal log analysis, path-traversal blocking, transient retry recovery, and missing-file handling.

## Run the Project
```bash
python module_03_resilience_files_and_testing/project_resilient_log_agent/log_agent.py
```

## Run the Tests
```bash
python -m unittest discover -s module_03_resilience_files_and_testing/project_resilient_log_agent -p "test_*.py" -v
```
