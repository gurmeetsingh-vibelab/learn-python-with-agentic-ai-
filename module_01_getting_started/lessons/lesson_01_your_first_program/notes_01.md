# Lesson 01: Your First Python Program

- **Lesson Goal:** Understand how Python reads and runs a `.py` file from **top to bottom**, display text with `print()`, and explain your code using `#` comments.
- **Estimated Time:** 20–25 minutes
- **Prerequisites:** None — zero coding experience required!

---

## Term-by-Term Glossary

Every new word, symbol, and AI term you will see in this lesson is explained below.

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Snippet |
| :--- | :--- | :--- | :--- |
| **Python script (`.py` file)** | A plain text file containing instructions for Python to run. | A printed recipe card. | `example_01.py` |
| **Top-to-bottom execution** | Python reads line 1, runs it, then moves to line 2, then line 3, and stops at the end. | Reading a checklist from first item to last. | `print("First")` then `print("Second")` |
| **`print()`** | A built-in command that displays text or values on your screen. | A loudspeaker or receipt printer. | `print("Agent online")` |
| **String (text)** | Letters, numbers, or symbols wrapped in quotes (`"..."` or `'...'`). | Words inside speech bubbles. | `"Hello, agent!"` |
| **Parentheses `( )`** | Symbols that wrap the information you pass into a command like `print()`. | A tray carrying items to the printer. | `print("Ready")` |
| **Comma `,` inside `print()`** | Separates multiple items you want to print on the same line (Python adds one space between them). | Listing groceries separated by spaces. | `print("Status:", "OK")` |
| **Comment `#`** | A line (or end-of-line note) that Python completely ignores; written only for humans. | A sticky note in the margin of a recipe. | `# This is ignored by Python` |
| **Terminal / console** | The text window where you run commands like `python3 ...` and see printed output. | A two-way radio with your computer. | `python3 example_01.py` |
| **Output** | Whatever text Python displays on the screen after running your script. | The printed receipt from a register. | `Status: ONLINE` |
| **Agentic AI / AI agent** | Software powered by an AI model that plans steps, runs tools, and reports progress. | A digital assistant that follows a checklist. | `print("[BOOT] Agent ready")` |
| **Log line** | A short status message printed while a program runs so humans can track what happened. | A pilot's flight log entry. | `print("[INFO] Step complete")` |

---

## Part 1: Core Python — Step by Step

### Step 1: Printing your very first line

```python
print("Hello, world!")
```

**Exact output:**
```text
Hello, world!
```

**What happened:**
- `print` tells Python: "show something on the screen."
- The opening `(` and closing `)` hold what should be shown.
- The double quotes `" "` tell Python that `Hello, world!` is plain text, not a Python command.
- Notice the quotes **do not** appear in the output!

### Step 2: Top-to-bottom execution

Python never skips around randomly. It runs one line at a time, starting at the top:

```python
print("Step 1: Wake up")
print("Step 2: Read instructions")
print("Step 3: Report ready")
```

**Exact output:**
```text
Step 1: Wake up
Step 2: Read instructions
Step 3: Report ready
```

**What happened:**
- Line 1 runs and finishes before Line 2 begins.
- Line 2 runs and finishes before Line 3 begins.
- If you swap Line 1 and Line 3, the output order swaps too.

### Step 3: Printing blank lines and multiple items

An empty `print()` creates a blank line. Passing items separated by commas prints them on one line with a single space between them:

```python
print("Report")
print()
print("Item:", "Battery", "Level:", 100)
```

**Exact output:**
```text
Report

Item: Battery Level: 100
```

**What happened:**
- `print("Report")` prints `Report`.
- `print()` prints nothing — just moves down one line to add breathing room.
- `print("Item:", "Battery", "Level:", 100)` joins all four pieces with a single space between each pair.

### Step 4: Writing comments with `#`

Anything after `#` on a line is ignored by Python. Use comments to explain *why* a step exists:

```python
# Announce the start of the program
print("Starting...")
# print("This line will NOT run because it starts with #")
print("Finished!")  # Inline comment at the end of a line
```

**Exact output:**
```text
Starting...
Finished!
```

**What happened:**
- Line 1 is ignored because it starts with `#`.
- Line 2 runs and prints `Starting...`.
- Line 3 is "commented out," so Python skips it completely.
- Line 4 runs `print("Finished!")` and ignores everything from `#` onward.

---

## Part 2: Agentic AI Connection

When engineers build real AI agents — like a customer-support bot or a research assistant — the very first thing an agent does when it starts up is **print a startup banner and clear log lines**. Why?

1. **Visibility:** When an agent handles dozens of requests, a clear banner separates one run from the next.
2. **Debugging:** If an agent stops halfway through a task, the last printed log line tells you *where* it stopped.
3. **Auditability:** Simple tags like `[BOOT]`, `[INFO]`, and `[WARN]` make logs quick for humans to scan.

```python
# Simulated startup log for a ticket-routing agent
print("[BOOT] Support Agent v1.0")
print("[BOOT] Connecting to tool registry...")
print("[INFO] Active mode:", "DRY RUN")
```

**Exact output:**
```text
[BOOT] Support Agent v1.0
[BOOT] Connecting to tool registry...
[INFO] Active mode: DRY RUN
```

Even enterprise multi-agent platforms rely on readable status lines just like these!

---

## Part 3: Line-by-Line Walkthrough of `example_01.py`

Open [`example_01.py`](example_01.py) and follow along as Python reads it from top to bottom.

- **Lines 1–2 (Header comments):** Explain what the file is and remind us Python runs top to bottom. Ignored by Python.
- **Lines 4–7 (Startup banner):**
  - Line 5 prints 40 `=` characters as a top border.
  - Line 6 prints `   SUPPORT TRIAGE AGENT - STARTING UP` (spaces inside quotes are kept exactly as typed!).
  - Line 7 prints 40 `=` characters as a bottom border.
- **Lines 9–10 (Blank line):** An empty `print()` adds visual spacing so the banner stands apart from the logs.
- **Lines 12–15 (`[BOOT]` log lines):** Three sequential `print()` calls simulate startup progress: loading configuration, choosing `mini-agent-1`, and confirming safety checks are enabled.
- **Lines 17–18 (Comma-separated `print()`):** Passes two text pieces (`"[INFO] Ready to handle ticket:"` and `"#1042"`). Python automatically puts **one space** between them.
- **Lines 20–23 (Closing block):** Prints a blank line, then `Status: ONLINE` (again joined by one automatic space), then a closing divider of 40 `=` characters.

**Exact full output of `example_01.py`:**
```text
========================================
   SUPPORT TRIAGE AGENT - STARTING UP
========================================

[BOOT] Loading configuration...
[BOOT] Model selected: mini-agent-1
[BOOT] Safety checks: enabled
[INFO] Ready to handle ticket: #1042

Status: ONLINE
========================================
```

---

## Part 4: Common Errors & How to Fix Them

Error messages look intimidating at first, but Python always tells you the **error type**, **line number**, and **reason**. Read them from the bottom up!

### 1. Missing closing quote
```python
print("Agent ready)
```
**Verbatim Python error:**
```text
SyntaxError: unterminated string literal (detected at line 1) (script.py, line 1)
```
- **Why it happened:** Python saw the opening `"` before `Agent`, then kept scanning to the end of the line looking for the matching closing `"`.
- **Fix:** Add the closing quote before `)`: `print("Agent ready")`.

### 2. Missing closing parenthesis
```python
print("Agent ready"
```
**Verbatim Python error:**
```text
SyntaxError: '(' was never closed (script.py, line 1)
```
- **Why it happened:** Every `(` needs a matching `)`.
- **Fix:** Add `)` at the end: `print("Agent ready")`.

### 3. Capitalizing `print`
```python
Print("Hello")
```
**Verbatim Python error:**
```text
NameError: name 'Print' is not defined
```
- **Why it happened:** Python is **case-sensitive** — `print` and `Print` are completely different words.
- **Fix:** Always use lowercase: `print("Hello")`.

### 4. Accidental leading space
```python
 print("Hello")
```
**Verbatim Python error:**
```text
IndentationError: unexpected indent (script.py, line 1)
```
- **Why it happened:** In Python, spaces at the very beginning of a line have special meaning (you will learn why in Module 03). Top-level lines must start at column 1.
- **Fix:** Remove the extra space before `print`: `print("Hello")`.

---

## Part 5: Quick Check Quiz

Try answering these before peeking below!

1. In what order does Python run the lines inside a `.py` file?
2. What does Python do with any text after `#` on a line?
3. What does an empty `print()` display?
4. When you write `print("Status:", "ONLINE")`, how many spaces does Python insert between `"Status:"` and `"ONLINE"`?
5. Why does `Print("Hi")` cause a `NameError`?

<details>
<summary><strong>Click to reveal answers</strong></summary>

1. Strictly from **top to bottom**, one line at a time.
2. It completely **ignores** it — comments are only for human readers.
3. A **blank line** (it moves the cursor down one line).
4. **One** single space automatically.
5. Python is **case-sensitive**, and the built-in command is lowercase `print`, not `Print`.

</details>

### Mini Extension Challenge

Edit a copy of your solution to print a **4-line shutdown banner** right after the startup banner:
- A blank line
- `[INFO] Task complete.`
- `[BOOT] Shutting down safely...`
- `Status: OFFLINE`

---

## Run Commands

Run these from the repository root (`learn-python-with-agentic-ai-/`):

```bash
python3 module_01_getting_started/lessons/lesson_01_your_first_program/example_01.py
python3 module_01_getting_started/lessons/lesson_01_your_first_program/exercise_01.py
python3 module_01_getting_started/lessons/lesson_01_your_first_program/solution_01.py
```
