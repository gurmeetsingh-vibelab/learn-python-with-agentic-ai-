# Project: Smart Support Ticket Router & Safety Gate

A small, zero-dependency CLI tool (~60 lines) that combines **every concept from Module 03** — comparisons, membership checks, truthiness & `None` checks, `if`/`elif`/`else`, boolean logic (`and`/`or`/`not`), safety-first ordering, and conditional expressions — using **only Modules 01–03 Python**.

---

## Architecture & Decision Funnel

```text
  User Inputs (ticket, tier, cost, confidence, last_error, approval)
        │
        ▼
  1. Clean & Normalize (.strip(), .lower(), blank error -> None)
        │
        ▼
  2. Intent Detection (outage -> security -> billing -> general)
        │
        ▼
  3. Safety-First 3-Tier Autonomy Ladder
        ├── blank ticket?                        ──▶ ask_clarification
        ├── last_error is not None?              ──▶ escalate
        ├── high_risk and not has_approval?      ──▶ escalate
        ├── active outage for pro/enterprise?    ──▶ escalate
        ├── confidence < 0.70?                   ──▶ ask_clarification
        └── all safety gates passed!             ──▶ execute
        │
        ▼
  Formatted Routing Report
```

---

## Files

- [`ticket_router.py`](ticket_router.py) — The router & safety gate script (Modules 01–03 only; no `def`, loops, collections, `try`, or `import`).
- [`check_project.py`](check_project.py) — Automated test runner that feeds 8 realistic ticket scenarios into `ticket_router.py` and prints `[PASS]`/`[FAIL]`.

---

## Run Commands

### Run interactively
```bash
python3 module_03_decisions_and_routing/project_ticket_router/ticket_router.py
```

### Run with piped sample input
```bash
printf "URGENT: Checkout returning 503\nEnterprise\n0\n0.92\n\nno\n" | \
  python3 module_03_decisions_and_routing/project_ticket_router/ticket_router.py
```

### Run all automated checks
```bash
python3 module_03_decisions_and_routing/project_ticket_router/check_project.py
```

---

## Extension Challenges

1. **Add an `"account"` intent:** Route `"password"`, `"login"`, or `"2fa"` to `"account-support"`.
2. **VIP billing SLA:** Show an `SLA` line in the report (`15m` for `outage`, `10m` for `security`, `120m` for `billing`, `240m` for `general`).
3. **Warn on `"free"` tier high-cost refunds:** Require `has_approval` whenever `clean_tier == "free"` and `action_cost > 25.0`.
4. **Input typo protection:** Treat `"y"` as approved in addition to `"yes"`.
