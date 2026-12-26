# Lesson 06: Strings, Quotes, and Escape Characters

- **Lesson Goal:** Create single-line and multi-line text safely using `'...'`, `"..."`, escape sequences, raw strings (`r"..."`), and triple quotes (`"""..."""`).
- **Estimated Time:** 20–25 minutes
- **Prerequisites:** Module 01 (`module_01_getting_started` — `print()`, variables, data types, `input()`)

> **Zero-Forward-Reference Note:** Every code snippet in this lesson uses only concepts from Lessons 01–06 (no `+` string joining, no `*` repetition, no `len()`, no string methods, no f-strings, and no `if`/`for`/`def`).

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Snippet |
| :--- | :--- | :--- | :--- |
| **String (`str`)** | Text made of characters (letters, digits, spaces, symbols) | A printed sentence on a sticky note | `role = "HelperBot"` |
| **Single / Double quotes (`'...'`, `"..."`)** | Markers showing where a string starts and ends | Bookends around a row of letters | `name = 'Maya'` |
| **Escape character (`\`)** | A backslash telling Python the next character is special | A secret signal tap before a command | `line = "Line 1\nLine 2"` |
| **Newline (`\n`)** | Moves text down to the next line | Pressing **Enter** on your keyboard | `print("A\nB")` |
| **Tab (`\t`)** | Adds horizontal indentation spacing | Pressing **Tab** on your keyboard | `print("Key:\tValue")` |
| **Escaped quote (`\"`, `\'`)** | Prints a quote literally instead of ending the string | Quotation marks inside a spoken quote | `msg = "Say \"Hi\""` |
| **Escaped backslash (`\\`)** | Prints one literal backslash character | Drawing a slash inside a label | `p = "C:\\logs"` |
| **Raw string (`r"..."`)** | Treats backslashes as ordinary text, not escapes | "Type exactly what I wrote" mode | `p = r"C:\new\log.txt"` |
| **Triple quotes (`"""..."""`)** | Creates a multi-line string spanning several lines | Writing a full paragraph in a text box | `p = """Line 1\nLine 2"""` |
| **System prompt** | Hidden instructions telling an AI agent how to behave | A job description handed to a new employee | `sys_msg = """Be concise."""` |
| **User prompt** | The actual message or question sent by a human | A customer ticket arriving in an inbox | `usr_msg = "Help with login"` |
| **JSON** | Structured text using `{}` and `"double quotes"` for data | A neatly labeled form computers read | `j = "{\"ok\": true}"` |

---

## Part 1: Core Python — Step by Step

### 1. Single Quotes and Double Quotes Work the Same Way
Python lets you wrap text in either `'...'` or `"..."`. Pick the style that avoids colliding with quotes inside your text.

```python
agent_a = 'TriageBot'
agent_b = "BillingBot"
print("A:", agent_a)
print("B:", agent_b)
```

Output:
```text
A: TriageBot
B: BillingBot
```

### 2. Mixing Quotes Cleanly
If your text has an apostrophe (`'`), wrap it in double quotes (`"`). If your text has double quotes (`"`), wrap it in single quotes (`'`).

```python
msg_a = "I can't reset my password."
msg_b = 'The banner says "Maintenance".'
print(msg_a)
print(msg_b)
```

Output:
```text
I can't reset my password.
The banner says "Maintenance".
```

### 3. Escape Sequences: `\n`, `\t`, `\"`, `\'`, and `\\`
Sometimes a single string needs line breaks, indentation, both quote types, or backslashes. Put a backslash `\` in front of special characters to escape them.

```python
report = "Report:\n\tUser:\t\"Ana\"\n\tNote:\tIt's fixed"
print(report)
```

Output:
```text
Report:
	User:	"Ana"
	Note:	It's fixed
```

Each `\n` starts a new line, each `\t` inserts a tab stop, and `\"` inserts a literal `"` without ending the string early. To print a literal backslash, write `\\`:

```python
folder = "C:\\agents\\data"
print(folder)
```

Output:
```text
C:\agents\data
```

### 4. Raw Strings (`r"..."`)
Windows paths and regular expressions are full of backslashes. Without `r`, Python thinks `\n` in `C:\new\test` is a newline and `\t` is a tab! Adding `r` right before the opening quote tells Python: "keep every backslash literal."

```python
normal_path = "C:\new_logs\temp.txt"
raw_path = r"C:\new_logs\temp.txt"
print("Normal:", normal_path)
print("Raw:", raw_path)
```

Output:
```text
Normal: C:
ew_logs	emp.txt
Raw: C:\new_logs\temp.txt
```

### 5. Triple-Quoted Strings (`"""..."""`)
When text spans multiple lines, writing `\n` everywhere becomes hard to read. Triple quotes preserve line breaks and spaces exactly as you type them, and let you include single and double quotes inside without escaping.

```python
note = """Line one stays here.
Line two mentions "JSON" and 'text'.
Line three ends the note."""
print(note)
```

Output:
```text
Line one stays here.
Line two mentions "JSON" and 'text'.
Line three ends the note.
```

---

## Part 2: Agentic AI Connection

AI agents constantly send two distinct strings to a model:
1. A **system prompt** (rules, role, output format — often requiring **JSON**, which strictly uses `"double quotes"` around every key and string value).
2. A **user prompt** (messy real-world text containing apostrophes like `"can't"`, quotes like `"Error 401"`, and line breaks).

Without triple quotes and escaping, storing a JSON-formatted system prompt inside Python breaks immediately with a `SyntaxError`. Here is a clean, readable prompt pair:

```python
system_rules = """Classify the ticket and reply ONLY in JSON:
{"category": "billing | login", "urgent": true}"""

ticket = "I can't pay — page says \"Card declined\"."
print("SYSTEM:")
print(system_rules)
print("USER:", ticket)
```

Output:
```text
SYSTEM:
Classify the ticket and reply ONLY in JSON:
{"category": "billing | login", "urgent": true}
USER: I can't pay — page says "Card declined".
```

And whenever an agent logs or reads a Windows file path such as `r"C:\agents\logs\ticket_01.txt"`, a raw string stops `\t` or `\n` inside folder names from silently corrupting the path!

---

## Part 3: Line-by-Line Walkthrough of `example_06.py`

Let's trace `example_06.py` from top to bottom:

- **Lines 1–2:** Comments (`#`) explaining the lesson and Agentic AI goal. Python ignores them.
- **Lines 5–8:** Creates `agent_name` using single quotes (`'HelperBot'`) and `model_name` using double quotes (`"agent-mini-1"`), then prints both with labels.
- **Lines 11–14:** Shows quote mixing. `user_quote_a` uses `"..."` so the apostrophe in `can't` works naturally. `user_quote_b` uses `'...'` so `"Session expired"` prints with double quotes.
- **Lines 17–18:** `alert_text` packs three lines into one string using `\n` (newline), `\t` (tab), and `\"` around `"503 Unavailable"`.
- **Lines 20–21:** `escaped_apostrophe` uses single quotes on the outside, so every inner apostrophe needs `\'`.
- **Lines 23–24:** `escaped_path` doubles every backslash (`\\`) so Python prints `C:\agents\logs\ticket_01.txt`.
- **Lines 27–28:** `raw_log_path` uses `r"..."` and produces the exact same path text — much easier to read and edit.
- **Lines 31–41:** Creates two triple-quoted strings:
  - `system_prompt` holds multi-line instructions plus a JSON example with unescaped double quotes (`"intent"`, `"priority"`, `"reply"`).
  - `user_prompt` holds a multi-line customer email containing both double quotes and single quotes (`'Error 401'`).
- **Lines 43–46:** Prints separator labels (`--- SYSTEM PROMPT ---` and `--- USER PROMPT ---`) and displays both prompts.

---

## Part 4: Common Errors & How to Fix Them

### 1. Unescaped quote inside a matching quote
```python
msg = "Error says "503""
```
Verbatim Python 3.12 error:
```text
SyntaxError: invalid syntax
```
**Why & Fix:** Python thinks the second `"` ends the string right before `503`. Either wrap the outside in single quotes (`'Error says "503"'`) or escape inner quotes (`"Error says \"503\""`).

### 2. Missing closing quote
```python
prompt = "Hello agent
```
Verbatim Python 3.12 error:
```text
SyntaxError: unterminated string literal (detected at line 1)
```
**Why & Fix:** Every opening quote needs a matching closing quote on the same line (unless you use triple quotes `"""..."""` for multi-line text).

### 3. Ending a raw string with a single backslash
```python
path = r"C:\agents\logs\"
```
Verbatim Python 3.12 error:
```text
SyntaxError: unterminated string literal (detected at line 1)
```
**Why & Fix:** Even in a raw string, `\"` still escapes the closing quote! Drop the trailing backslash (`r"C:\agents\logs"`) or use a normal escaped string (`"C:\\agents\\logs\\"`).

### 4. Forgetting `r` on a Windows path (silent bug!)
```python
print("C:\new\test.log")
```
**Why & Fix:** No error is raised, yet `\n` becomes a line break and `\t` becomes a tab. Prefix with `r`: `print(r"C:\new\test.log")`.

---

## Part 5: Quick Check Quiz

1. Why does `"I can't sign in"` work without a backslash?
2. What do `\n` and `\t` print?
3. What problem does `r"C:\new_agents\run.log"` prevent?
4. When is a triple-quoted string (`"""..."""`) a better choice than `\n`?
5. Why can `r"C:\folder\"` raise a `SyntaxError`?

### Answers
1. Because the outer delimiter is `"`, Python ignores `'` inside the string.
2. `\n` starts a new line; `\t` inserts a tab space.
3. It prevents `\n` from turning into a newline (corrupting the file path).
4. Whenever you write multi-line prompts, JSON examples, or text containing both `'` and `"`.
5. Even in raw strings, a backslash right before the closing quote escapes that quote, leaving the string unterminated.

### Mini Extension Challenge
Add a second JSON example inside `system_prompt` in `exercise_06.py` showing a nested key (like `"action": "escalate"`), and store a mock macOS/Linux path alongside your Windows raw path.

---

## Run Commands

```bash
python3 module_02_text_and_prompts/lessons/lesson_06_strings_quotes_and_escapes/example_06.py
python3 module_02_text_and_prompts/lessons/lesson_06_strings_quotes_and_escapes/exercise_06.py
python3 module_02_text_and_prompts/lessons/lesson_06_strings_quotes_and_escapes/solution_06.py
```
