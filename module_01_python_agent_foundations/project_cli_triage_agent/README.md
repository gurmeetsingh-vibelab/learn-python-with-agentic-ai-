# Module 01 Project: CLI Support Ticket Triage Agent

## Goal
Combine **prompt formatting**, **deterministic routing**, **max-step loop guards**, and **modular tool functions** into a working Support Ticket Triage Agent.

## How It Works
1. Cleans and formats the incoming customer ticket into an agent prompt.
2. Runs a bounded Think-Act-Observe loop (`max_steps=4`).
3. Calls diagnostic tools based on ticket intent:
   - `lookup_account(email)` -> tier (`enterprise`, `pro`, `free`) and SLA status
   - `check_service_status(service)` -> live operational health (`healthy`, `degraded`)
   - `lookup_billing(email)` -> recent failed charges or duplicate invoices
4. Outputs a structured resolution report with severity (`P1`–`P3`), route (`auto_resolve` vs `escalate_human`), steps used, and full observation trace.

## Run the Project
```bash
python module_01_python_agent_foundations/project_cli_triage_agent/agent.py
```

## Run the Tests
```bash
python -m unittest discover -s module_01_python_agent_foundations/project_cli_triage_agent -p "test_*.py" -v
```
