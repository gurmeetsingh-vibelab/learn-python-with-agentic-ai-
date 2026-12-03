# Top Hiring-Relevant Agentic AI Projects (2026 Engineering Guide)

Hiring managers for **Agentic AI Engineer / Applied AI Engineer** roles filter out basic ChatGPT wrappers and simple "PDF Q&A RAG" demos. Teams hiring in production want proof that you can solve **reliability, statefulness, security, tool decoupling, and evaluation**.

Below are the **5 highest-signal portfolio projects** currently valued in hiring, followed by how our curriculum builds up to them.

---

## 1. Enterprise Ops & Incident Response Multi-Agent Platform *(Recommended Flagship Capstone)*
* **What it does:** Investigates production alerts by querying log stores, metrics databases, and runbooks across decoupled tools, proposes remediation steps, pauses for **Human-in-the-Loop (HITL)** approval before executing changes, and outputs a cited post-incident report.
* **Why hiring managers love it:**
  * Demonstrates **stateful cyclic workflows** (Router -> Researcher -> Executor -> Verifier), not brittle linear chains.
  * Uses **MCP (Model Context Protocol)** to isolate database/log/ticketing tools into independent servers.
  * Includes **HITL checkpoints** (SQLite/Postgres persistence + pause/resume) for risky actions.
  * Ships with an **automated `evals/` suite** measuring Task Completion Rate, Tool Selection Accuracy, Step Efficiency, and Groundedness.

## 2. Autonomous PR Review & Repo-Level Coding Agent
* **What it does:** Clones or reads a repository, reproduces a failing test in a **sandboxed environment**, locates root causes via AST/ripgrep search, proposes a minimal diff, runs tests to verify, and opens a structured review report.
* **Why hiring managers love it:**
  * Shows mastery of **execution sandboxing**, **subprocess/tool safety**, **iterative self-correction loops** (edit -> test -> read traceback -> fix), and **diff/patch validation**.
  * Directly mirrors real enterprise dev-productivity agents.

## 3. Compliance-Grade Hybrid RAG & Citation-Verified Research Agent
* **What it does:** Answers complex multi-hop questions across messy PDFs, SQL tables, and policies using **Hybrid Search (BM25 + Vector)**, re-ranking, and a **Verifier Agent** that rejects claims lacking exact source spans.
* **Why hiring managers love it:**
  * Goes way beyond naive `chunk -> embed -> prompt`: tackles **hallucination prevention**, **faithfulness scoring**, and **structured JSON citations** with PII redaction.

## 4. FinOps / Customer-Support Refund & Policy Action Agent (with RBAC & Guardrails)
* **What it does:** Handles customer billing/refund requests by checking order databases and policy rules, enforcing **deterministic guardrails** (e.g., max refund threshold, user role permissions, prompt-injection defense), escalating edge cases to humans.
* **Why hiring managers love it:**
  * Proves you know **what NOT to leave to the LLM**—combining deterministic Python policy engines with LLM reasoning, audit logs, and cost/latency budgets.

## 5. Automated Agent Evaluation & Red-Teaming Harness ("Evals Platform")
* **What it does:** A test runner that executes an agent against 30+ golden scenarios + adversarial prompt-injection cases, captures **OpenTelemetry-style step traces**, computes **trajectory accuracy & LLM-as-a-judge scores**, and fails CI on regressions.
* **Why hiring managers love it:**
  * **Evals are the #1 differentiator** between hobbyists and production AI engineers. Almost every senior AI interview asks: *"How do you test a non-deterministic agent before deploying prompt/model changes?"*

---

## How This Course Maps to Hiring Readiness

| Hiring Skill | Where You Master It in This Repo |
| :--- | :--- |
| Clean Python, typing, contracts, structured outputs | Modules 01, 02, 04 |
| Error recovery, sandboxing, audit logs, unit testing | Module 03 |
| Async parallel tool calls, rate limiting, streaming | Module 05 |
| Persistent memory, Hybrid RAG, citation verification | Module 06 |
| Cyclic State Graphs, MCP Servers/Clients, HITL gates | Module 07 |
| Multi-agent orchestration, guardrails, telemetry, evals | **Module 08 Capstone** (combines Projects #1, #3, #4, #5!) |
