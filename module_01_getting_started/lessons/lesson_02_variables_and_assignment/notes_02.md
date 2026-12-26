# Lesson 02: Variables & Assignment

- **Lesson Goal:** Store and reuse values with **variables**, understand why `=` means **assignment** (not math equality), follow `snake_case` naming rules, update variables, and mark fixed values with `ALL_CAPS` constants.
- **Estimated Time:** 25–30 minutes
- **Prerequisites:** Lesson 01 (`print()`, comments `#`, top-to-bottom execution)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Snippet |
| :--- | :--- | :--- | :--- |
| **Variable** | A named label pointing to a value stored in memory. | A labeled storage box holding one item. | `agent_name = "TriageBot"` |
| **Assignment `=`** | Stores the value on the **right** side into the variable name on the **left** side. | Putting a sticker label onto a box. | `current_step = 0` |
| **Value** | The actual piece of data stored inside a variable (text, number, etc.). | The item sitting inside the box. | `"mini-agent-1"` |
| **`snake_case`** | Naming style using all lowercase letters with underscores (`_`) between words. | Words linked by low tracks like a snake. | `model_name = "mini-agent-1"` |
| **Constant (`ALL_CAPS`)** | A variable written in all uppercase letters to signal "humans, please do not change this." | A warning label taped onto a fixed rule. | `MAX_STEPS = 5` |
| **Reassignment / updating** | Giving an existing variable a brand-new value (replacing the old one). | Swapping the item inside a labeled box. | `status = "RUNNING"` |
| **Counter update** | Reading a variable's current number, adding 1, and saving the result back into the same name. | Clicking a tally counter forward by one. | `current_step = current_step + 1` |
| **Keyword (reserved word)** | Special words Python reserves for its own grammar (like `class`, `for`, `if`). Cannot be used as variable names. | "Exit" signs you cannot rename as a desk label. | `# Do NOT write: class = "A"` |
| **Model name** | The identifier of the AI model an agent uses to think and write replies. | The engine model badge on a car. | `model_name = "mini-agent-1"` |
| **Step counter** | A number tracking how many actions an agent has taken so far. | A turn counter in a board game. | `current_step = 1` |

---

## Part 1: Core Python — Step by Step

### Step 1: Creating variables with `=`

Think of `=` as a **left-pointing arrow** (`name <- value`). Python always looks at the **right side first**, then attaches the **left-side name** to it:

```python
agent_name = "TriageBot"
max_steps = 5
print("Agent:", agent_name)
print("Max steps:", max_steps)
```

**Exact output:**
```text
Agent: TriageBot
Max steps: 5
```

**What happened:**
- Line 1 creates a label `agent_name` pointing to `"TriageBot"`.
- Line 2 creates a label `max_steps` pointing to `5`.
- Lines 3–4 pass those labels to `print()` **without quotes** so Python prints the stored values, not the words `agent_name`.

### Step 2: Naming rules & conventions

Python enforces strict **rules** (breaking them crashes your program) and community **conventions** (following them makes your code easy to read):

**Must follow (Python rules):**
- Allowed characters: letters (`a-z`, `A-Z`), digits (`0-9`), and underscore (`_`).
- **Cannot start with a digit** (`1agent` is invalid; `agent_1` is valid).
- **No spaces** (`agent name` is invalid; `agent_name` is valid).
- **Case-sensitive:** `status` and `Status` are two different variables.
- **No reserved keywords** like `class` or `for`.

**Should follow (Python style):**
- Use **`snake_case`** for regular variables: `agent_name`, `current_step`, `retry_limit`.
- Use **`ALL_CAPS`** for constants: `MAX_STEPS`, `DEFAULT_MODEL`, `AGENT_VERSION`.

```python
DEFAULT_MODEL = "mini-agent-1"
model_name = DEFAULT_MODEL
print("Model:", model_name)
```

**Exact output:**
```text
Model: mini-agent-1
```

**What happened:**
- `model_name = DEFAULT_MODEL` copies the reference so `model_name` now points to `"mini-agent-1"`.
- Important note: Python does **not** actually lock `ALL_CAPS` constants! It is a human agreement that tells readers "do not overwrite this during the run."

### Step 3: Updating (reassigning) a variable

In math, `x = x + 1` makes no sense. In Python, `=` means **assignment**, so it makes complete sense:
1. Evaluate the **right side** (`current_step + 1`).
2. Save that new value back into `current_step`.

```python
current_step = 0
print("Start:", current_step)
current_step = current_step + 1
print("After step 1:", current_step)
current_step = current_step + 1
print("After step 2:", current_step)
```

**Exact output:**
```text
Start: 0
After step 1: 1
After step 2: 2
```

**What happened:**
- First `current_step` holds `0`.
- On line 3, Python reads `0 + 1` → `1`, and stores `1` back into `current_step`.
- On line 5, Python reads `1 + 1` → `2`, and stores `2` back into `current_step`.

### Step 4: Variables replace outdated values

```python
status = "READY"
print("Now:", status)
status = "RUNNING"
print("Now:", status)
status = "DONE"
print("Now:", status)
```

**Exact output:**
```text
Now: READY
Now: RUNNING
Now: DONE
```

**What happened:**
- Each time you assign to `status`, the old value is replaced. Only the **most recent** value lives under that name.

---

## Part 2: Agentic AI Connection

Real AI agents juggle dozens of facts while working through a task:
- **Constants** define guardrails that must stay fixed — such as `MAX_STEPS = 5` (so an agent never loops forever and burns money) or `DEFAULT_MODEL = "mini-agent-1"`.
- **Variables** track live state that changes from moment to moment — such as `agent_name`, `current_step`, and `status` (`"READY"` → `"RUNNING"` → `"DONE"`).

Without variables, you would have to copy and paste hardcoded text everywhere. With variables, changing `DEFAULT_MODEL` on **one single line** updates every log line that uses it!

```python
MAX_STEPS = 5
agent_name = "RefundBot"
current_step = 0
current_step = current_step + 1
print(agent_name, "is on step", current_step, "of", MAX_STEPS)
```

**Exact output:**
```text
RefundBot is on step 1 of 5
```

---

## Part 3: Line-by-Line Walkthrough of `example_02.py`

Open [`example_02.py`](example_02.py) and trace every variable's value as Python runs from top to bottom.

- **Lines 4–7 (Constants block):**
  - `AGENT_VERSION = "1.0"`
  - `DEFAULT_MODEL = "mini-agent-1"`
  - `MAX_STEPS = 5`
- **Lines 9–13 (Variables block):**
  - `agent_name` → `"TriageBot"`
  - `model_name` → `"mini-agent-1"` (copied from `DEFAULT_MODEL`)
  - `current_step` → `0`
  - `status` → `"READY"`
- **Lines 15–21 (Print initial configuration):** Displays all 7 values cleanly using `print("Label:", variable)`.
- **Lines 23–27 (First step update):**
  - `status` changes from `"READY"` to `"RUNNING"`.
  - `current_step` changes from `0` to `0 + 1` = `1`.
  - Prints a blank line, then `Step updated to: 1 | Status: RUNNING`.
- **Lines 29–30 (Second step update):**
  - `current_step` changes from `1` to `1 + 1` = `2`. (`status` is still `"RUNNING"`.)
  - Prints `Step updated to: 2 | Status: RUNNING`.
- **Lines 32–34 (Final status):**
  - `status` changes from `"RUNNING"` to `"DONE"`.
  - Prints `Final step: 2 | Final status: DONE`.

| After line | `agent_name` | `current_step` | `status` |
| :---: | :---: | :---: | :---: |
| 13 | `"TriageBot"` | `0` | `"READY"` |
| 25 | `"TriageBot"` | `1` | `"RUNNING"` |
| 29 | `"TriageBot"` | `2` | `"RUNNING"` |
| 33 | `"TriageBot"` | `2` | `"DONE"` |

**Exact full output of `example_02.py`:**
```text
=== AGENT CONFIGURATION ===
Agent name: TriageBot
Version: 1.0
Model: mini-agent-1
Max steps allowed: 5
Starting step: 0
Status: READY

Step updated to: 1 | Status: RUNNING
Step updated to: 2 | Status: RUNNING
Final step: 2 | Final status: DONE
```

---

## Part 4: Common Errors & How to Fix Them

### 1. Typo in a variable name
```python
print(agent_nmae)
```
**Verbatim Python error:**
```text
NameError: name 'agent_nmae' is not defined
```
- **Why it happened:** Python looks for the exact spelling you defined (`agent_name`), not `agent_nmae`.
- **Fix:** Check spelling and capitalization: `print(agent_name)`.

### 2. Starting a variable name with a digit
```python
1agent = "Bot"
```
**Verbatim Python error:**
```text
SyntaxError: invalid decimal literal (script.py, line 1)
```
- **Why it happened:** Variable names cannot begin with a number.
- **Fix:** Put the number later or after an underscore: `agent_1 = "Bot"`.

### 3. Spaces or reserved keywords in a name
```python
agent name = "Bot"
```
```python
class = "Bot"
```
**Verbatim Python error (for both):**
```text
SyntaxError: invalid syntax (script.py, line 1)
```
- **Fix:** Replace spaces with underscores (`agent_name = "Bot"`), and choose a descriptive non-keyword name (`agent_class = "Bot"`).

### 4. Using a variable before defining it
```python
print(step)
step = 1
```
**Verbatim Python error:**
```text
NameError: name 'step' is not defined
```
- **Why it happened:** Python executes top to bottom, so on line 1 `step` does not exist yet!
- **Fix:** Assign first, then print: `step = 1` followed by `print(step)`.

### 5. Putting the value on the left of `=`
```python
5 = max_steps
```
**Verbatim Python error:**
```text
SyntaxError: cannot assign to literal here. Maybe you meant '==' instead of '='? (script.py, line 1)
```
- **Why it happened:** The variable name MUST be on the left side of `=`.
- **Fix:** Flip it: `max_steps = 5`.

---

## Part 5: Quick Check Quiz

1. What is the difference between `print("agent_name")` and `print(agent_name)`?
2. Which of these variable names are valid in Python: `max_steps`, `2nd_step`, `step count`, `step_2`?
3. If `current_step` is `3`, what is its value after `current_step = current_step + 1` runs?
4. Why do we write `MAX_STEPS = 5` in `ALL_CAPS`?
5. True or False: Python refuses to run your code if you change an `ALL_CAPS` constant.

<details>
<summary><strong>Click to reveal answers</strong></summary>

1. With quotes it prints the literal letters `agent_name`. Without quotes it prints the **value stored inside** the variable `agent_name`.
2. Valid: `max_steps`, `step_2`. Invalid: `2nd_step` (starts with digit), `step count` (contains space).
3. `4`.
4. It is a naming convention signaling to human readers that this value is a **constant** and should not be changed during the run.
5. **False** — `ALL_CAPS` is a human convention, not a rule enforced by Python.

</details>

### Mini Extension Challenge

In your own copy of `solution_02.py`, add a third step update (`step_count = step_count + 1`), change `model_name` to `"smart-agent-pro"`, and print a final line showing the updated model and step count.

---

## Run Commands

Run these from the repository root (`learn-python-with-agentic-ai-/`):

```bash
python3 module_01_getting_started/lessons/lesson_02_variables_and_assignment/example_02.py
python3 module_01_getting_started/lessons/lesson_02_variables_and_assignment/exercise_02.py
python3 module_01_getting_started/lessons/lesson_02_variables_and_assignment/solution_02.py
```
