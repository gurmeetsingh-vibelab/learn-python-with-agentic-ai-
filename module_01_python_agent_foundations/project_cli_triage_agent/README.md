# Module 01 Project: CLI Support Ticket Triage Agent

## 1. Problem Statement & What We Are Building
Customer support teams receive hundreds of incoming tickets every day ranging from critical production outages (`503` errors) to billing double-charges and simple *"How do I..."* questions.

In this project, you build a **CLI Support Ticket Triage Agent** using **only Python's core foundations** (Lessons 01–03):
- **Prompt Formatting (Lesson 01):** Cleans customer emails and ticket text with `.strip()` / `.lower()` and builds a structured agent prompt (`build_triage_prompt`).
- **Deterministic Routing & Loop Guards (Lesson 02):** Classifies intent (`outage`, `billing`, `general`), enforces a `while steps_taken < max_steps` loop limit, and branches on severity.
- **Modular Tool Functions & ReAct Loop (Lesson 03):** Packages every diagnostic capability into a clean, reusable Python function returning an observation string.

---

## 2. Architecture & Step-by-Step Execution Flow

```text
Incoming (customer_email, ticket_text)
   │
   ▼
[1. Prompt & Intent Prep] ──▶ build_triage_prompt() + classify_intent()
   │
   ▼
[2. Bounded Think-Act-Observe Loop (max_steps = 4)]
   ├── Step 1: tool_lookup_account(email) ──▶ "tier=enterprise/pro/free, sla=..."
   └── Step 2 (Intent Branch):
         ├── intent == "outage"  ──▶ tool_check_service_status("checkout-api" | "auth-api")
         ├── intent == "billing" ──▶ tool_lookup_billing(email)
         └── intent == "general" ──▶ standard FAQ match
   │
   ▼
[3. Deterministic Triage Decision] ──▶ Assign Severity (P1/P2/P3) + Decision Route
   │
   ▼
Structured Report Dict (prompt, intent, severity, decision, steps_taken, observations)
```

---

## 3. Diagnostic Tools & Decision Matrix

### Tools
| Tool Function | Input | Returns (Observation String) |
| :--- | :--- | :--- |
| `tool_lookup_account(email)` | Customer email | Subscription tier (`enterprise`, `pro`, `free`) and SLA (`15m`, `4h`, `48h`) |
| `tool_check_service_status(service_name)` | `"checkout-api"` or `"auth-api"` | Operational health (`status=degraded/healthy, error_rate=...`) |
| `tool_lookup_billing(email)` | Customer email | Billing anomaly check (`duplicate_charge=True/False, amount_usd=...`) |

### Severity & Routing Rules
| Condition Observed | Severity | Final Decision |
| :--- | :--- | :--- |
| `tier=enterprise` **AND** `status=degraded` | **`P1`** | `escalate_oncall` (page on-call engineer immediately) |
| `duplicate_charge=True` | **`P2`** | `escalate_billing_approval` (route for human refund sign-off) |
| Everything else | **`P3`** | `auto_resolve` (handle via automated documentation) |

---

## 4. Expected Outcome (Sample Run)

Running `agent.py` processes 3 realistic tickets and prints:
```text
============================================================
Customer: cto@globex.com | Intent: outage
Severity: P1 | Decision: escalate_oncall | Steps: 2
  - lookup_account -> tier=enterprise, sla=15m
  - check_service_status(checkout-api) -> status=degraded, error_rate=18%
============================================================
Customer: dev@indie.io | Intent: billing
Severity: P2 | Decision: escalate_billing_approval | Steps: 2
  - lookup_account -> tier=pro, sla=4h
  - lookup_billing -> duplicate_charge=True, amount_usd=49.00
============================================================
Customer: user@example.com | Intent: general
Severity: P3 | Decision: auto_resolve | Steps: 2
  - lookup_account -> tier=free, sla=48h
  - general_faq_lookup -> matched standard documentation
```

---

## 5. How to Run & Verify

### Run the Agent
```bash
python module_01_python_agent_foundations/project_cli_triage_agent/agent.py
```

### Run the Automated Unit Tests (4 test cases)
```bash
python -m unittest discover -s module_01_python_agent_foundations/project_cli_triage_agent -p "test_*.py" -v
```
The test suite verifies:
1. Enterprise outage escalates to `P1` (`escalate_oncall`) in 2 steps.
2. Duplicate billing charge routes to `P2` (`escalate_billing_approval`).
3. General FAQ question auto-resolves as `P3` (`auto_resolve`).
4. Setting `max_steps=1` strictly caps execution at 1 step.

---

## 6. Extension Challenges (Try After Passing Tests)
1. Add an `"auth"` service check so tickets mentioning `"login"` or `"password"` inspect `"auth-api"` explicitly.
2. Add a `"security"` intent (matching `"breach"`, `"hacked"`, `"leaked"`) that always escalates as `P1`.
3. Accept a live ticket from the terminal using Python's `input()` inside `main()`!
