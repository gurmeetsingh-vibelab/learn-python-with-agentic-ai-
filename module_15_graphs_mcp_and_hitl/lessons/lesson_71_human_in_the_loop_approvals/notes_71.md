# Lesson 71: Human-in-the-Loop (HITL) Approvals

**Lesson Goal:** Pause autonomous agents before high-risk actions using risk classification, immutable `InterruptRequest` snapshots, pending-action queues, single-use `uuid.uuid4()` resume tokens, append-only audit logs, and double-resume protection.  
**Estimated Time:** 30–35 minutes  
**Prerequisites:** Modules 01–14 (frozen dataclasses, `uuid`, `datetime`, `Literal`, dicts, sets, custom exceptions)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **Risk classification** | Labeling every tool `read_only`, `write`, or `destructive`. | Traffic lights: green (go), yellow (check), red (stop & sign off). | `classify_risk("deploy_prod") -> "destructive"` |
| **Fail-safe default** | Treating unknown tools as highest risk (`destructive`) instead of safe. | Locking any unlabeled door until a manager approves entry. | `RISK_POLICY.get(tool, "destructive")` |
| `InterruptRequest` | Immutable snapshot of the paused action, args, risk, and reason. | A signed change-request ticket waiting on the manager's desk. | `InterruptRequest(resume_token=..., ...)` |
| **Pending queue** | Dictionary storing awaiting-approval interrupts keyed by `resume_token`. | The "Needs Sign-Off" tray in an approval workflow. | `self.pending[token] = req` |
| `resume_token` | Cryptographically random single-use ID (`uuid.uuid4()`) identifying one pause. | A one-time valet ticket torn in half when you pick up the car. | `f"tok_{uuid.uuid4().hex[:12]}"` |
| **Audit log** | Append-only history recording reviewer, decision, note, and UTC timestamp. | A bank teller ledger where entries are never erased. | `self.audit_log.append(record)` |
| **Double-resume guard** | Blocking any second attempt to approve/reject an already-resolved token. | Refusing to pay out the same refund check twice. | `if resume_token in self.resolved: raise DoubleResumeError(...)` |

---

## Part 1: Core Python — Step by Step

### 1.1 Generating Unique Resume Tokens with `uuid.uuid4()`
Never use sequential integers (`1, 2, 3`) for approval tokens—they are easy to guess or collide across restarts. Python's stdlib `uuid.uuid4()` generates a random 128-bit UUID safe to embed in URLs, Slack buttons, or SQLite rows once converted to `str` / `.hex`:

```python
import uuid

tok = f"tok_{uuid.uuid4().hex[:12]}"
print(len(tok), tok.startswith("tok_"))
```

**Exact output:**
```text
16 True
```

### 1.2 Single-Use State Machine: `pending -> resolved`
An interrupt token must transition **exactly once**:
1. Created → stored in `pending[token]`.
2. Resolved (`approved` or `rejected`) → popped from `pending`, saved in `resolved[token]`, and appended to `audit_log`.
3. Replayed → rejected immediately with `DoubleResumeError` (checked **before** `pending.pop(...)` so the caller gets an explicit replay error instead of a vague `UnknownResumeTokenError`).

### 1.3 Immutable Snapshots Prevent Tampering
Making both `InterruptRequest` and `AuditRecord` `@dataclass(frozen=True)` guarantees no downstream code can silently alter the approved `tool_name`, `arguments`, or `reviewer` after sign-off. Note that we also copy `arguments=dict(arguments)` when creating the request so mutating the caller's dict later cannot corrupt the snapshot.

---

## Part 2: Agentic AI Connection

### 2.1 Autonomy Ladder: Auto-Run Reads, Gate Writes & Destructives
Production agents don't ask permission to read logs—that ruins UX. And they never run refunds, SQL writes, or production deploys unsupervised—that causes outages.

| Tool Example | Risk Level | Agent Behavior |
| :--- | :--- | :--- |
| `get_order`, `check_service` | `read_only` | Execute immediately (zero friction). |
| `issue_refund`, `update_sql_row` | `write` | Pause, emit `InterruptRequest`, wait for reviewer token. |
| `delete_account`, `deploy_prod` | `destructive` | Pause, require explicit senior sign-off + reason. |
| `mystery_script` (unknown) | `destructive` | Fail safe! Always pause for human review. |

### 2.2 Why Double-Resume Prevention Is Non-Negotiable
In real Slack/web approval UIs, reviewers **double-click** buttons, webhooks **retry** on timeouts, and tabs stay open after someone else already acted. Without a single-use `resume_token` guard backed by durable storage (Module 15's project uses SQLite), a single user click could trigger **two \$250 refunds** or **two production deploys**.

---

## Part 3: Line-by-Line Walkthrough of `example_71.py`

1. **Risk Policy & Exceptions (lines 12–34):** Maps known tools to `read_only`, `write`, or `destructive`. Defines `ApprovalError`, `UnknownResumeTokenError`, and `DoubleResumeError`.
2. **`InterruptRequest` & `AuditRecord` (lines 37–59):** Frozen dataclasses representing the paused action snapshot and its final audited decision.
3. **`classify_risk(...)` (lines 62–64):** Returns `RISK_POLICY.get(tool_name, "destructive")`—fail-safe by default.
4. **`ApprovalGate` (lines 71–127):**
   - `requires_approval(tool_name)` returns `True` for anything other than `read_only`.
   - `request_interrupt(...)` creates a unique `tok_<12 hex>` token, copies `arguments` with `dict(arguments)`, stores the snapshot in `self.pending`, and returns it.
   - `resolve(resume_token, approved, reviewer, note)` checks `self.resolved` **first** to raise `DoubleResumeError`, pops from `self.pending` (raising `UnknownResumeTokenError` if missing), writes an `AuditRecord` to both `self.resolved` and `self.audit_log`, and returns it.
5. **`main()` (lines 130–167):** Prints risk tiers (including `mystery_script`), queues a refund and a production deploy, approves one (`alice`), rejects one (`bob`), confirms the pending queue drains to `0`, and demonstrates `DoubleResumeError` blocking a replay.

**Verified output from `example_71.py`:**
```text
Risk [get_order]: read_only | needs_approval=False
Risk [issue_refund]: write | needs_approval=True
Risk [deploy_prod]: destructive | needs_approval=True
Risk [mystery_script]: destructive | needs_approval=True

=== Queueing Two High-Risk Actions ===
Pending queue size: 2
Resolved 1: issue_refund -> approved by alice
Resolved 2: deploy_prod -> rejected by bob
Pending queue size after resolve: 0

=== Double-Resume Protection Demo ===
Blocked replay: Resume token 'tok_ff32cb39aa0d' was already resolved as 'approved'
```

*(The random hex suffix in `tok_...` changes on every run.)*

---

## Part 4: Common Errors & Fixes

All four error lines below were reproduced verbatim on Python 3.12.16:

### 1. Popping a token twice without checking `resolved` first
```text
KeyError: 'tok_1'
```
**Fix:** Check `if resume_token in self.resolved: raise DoubleResumeError(...)` *before* calling `self.pending.pop(resume_token, None)`.

### 2. Passing a raw `UUID` object to `json.dumps(...)`
```text
TypeError: Object of type UUID is not JSON serializable
```
**Fix:** Always store and serialize the token as a string using `str(uuid.uuid4())` or `uuid.uuid4().hex`.

### 3. Adding an unhashable `dict` argument snapshot to a `set`
```text
TypeError: unhashable type: 'dict'
```
**Fix:** Deduplicate or track resolved actions by their immutable string `resume_token`, not by the raw request dictionary.

### 4. Trying to overwrite an immutable `AuditRecord` after resolution
```text
dataclasses.FrozenInstanceError: cannot assign to field 'status'
```
**Fix:** Treat audit records as append-only. If a decision must be superseded, append a new record rather than mutating history.

---

## Part 5: Quick Check Quiz & Mini Challenge

1. **Why should `classify_risk(tool_name)` default to `"destructive"` for unknown tools?**
   <details><summary>Show Answer</summary>Fail-safe design: if someone registers a brand-new tool and forgets to update <code>RISK_POLICY</code>, it pauses for human review rather than running unsupervised.</details>

2. **Why does `resolve()` check `self.resolved` *before* popping from `self.pending`?**
   <details><summary>Show Answer</summary>To distinguish a <i>replayed</i> token (<code>DoubleResumeError</code>) from a <i>fabricated/non-existent</i> token (<code>UnknownResumeTokenError</code>).</details>

3. **Why copy `arguments` with `dict(arguments)` when constructing `InterruptRequest`?**
   <details><summary>Show Answer</summary>A frozen dataclass only stops reassigning the attribute—if the caller mutates the original dict later, the snapshot would silently change unless copied.</details>

4. **Name two real-world causes of double-resume in an approval workflow.**
   <details><summary>Show Answer</summary>Human double-clicks on approve buttons, webhook retries after network timeouts, or two operators clicking the same alert simultaneously.</details>

5. **What minimum fields belong in an HITL `AuditRecord`?**
   <details><summary>Show Answer</summary>Token, session ID, tool name, risk level, decision (<code>approved</code>/<code>rejected</code>), reviewer identity, optional note/reason, and UTC timestamp.</details>

### Mini Extension Challenge
Add an **expiration TTL** (`expires_at`) to `InterruptRequest` in `example_71.py`. Raise a custom `ExpiredResumeTokenError` if a reviewer tries to approve a token after its deadline passes.

---

## Run Commands

Run from the repository root (`learn-python-with-agentic-ai-`):

```bash
python3 module_15_graphs_mcp_and_hitl/lessons/lesson_71_human_in_the_loop_approvals/example_71.py
python3 module_15_graphs_mcp_and_hitl/lessons/lesson_71_human_in_the_loop_approvals/exercise_71.py
python3 module_15_graphs_mcp_and_hitl/lessons/lesson_71_human_in_the_loop_approvals/solution_71.py
```
