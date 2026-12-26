# Lesson 20: Interactive CLI Loops

**Lesson Goal:** Build a safe multi-turn interactive session using `while True:`, clean `'q'`/`'quit'` exits, and loop-based input validation using `.strip()` and `.isdigit()` (no `try`/`except` needed!).  
**Estimated Time:** 25 minutes  
**Prerequisites:** Lessons 16–19 (`while`, `break`, `continue`, accumulators), Module 01 (`input()`, `int()`), Module 02 (`.strip()`, `.lower()`)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| `while True:` | An intentional loop that repeats until an internal `break` stops it. | A help desk staying open until closing time. | `while True:` |
| **Sentinel / exit command** | A special input value (like `'q'` or `'quit'`) that signals "stop now". | Saying "goodbye" to end a phone call. | `if ticket.lower() == "q": break` |
| **Input validation loop** | A loop that re-asks the user until they enter acceptable data. | A form highlighting a blank required field. | `if retries_raw.isdigit():` |
| `.isdigit()` | String method returning `True` if non-empty and all characters are digits `0–9`. | Checking every character is a digit before turning it into an integer. | `"3".isdigit()` -> `True` |
| **Range guard** | Verifying a parsed number sits inside allowed limits (`1` to `5`). | Ensuring a tip percentage isn't `0` or `999`. | `if 1 <= max_retries <= 5:` |
| **Multi-turn shell** *(AI)* | An interactive CLI where a human sends prompt after prompt to an agent. | Chatting turn by turn with a triage assistant. | `Ticket (or 'q' to quit): ` |

---

## Part 1: Core Python — Step by Step

### 1.1 The `while True:` + `'q'`/`'quit'` pattern
```python
while True:
    cmd = input("Command ('q' to quit): ").strip().lower()
    if cmd == "q" or cmd == "quit":
        print("Goodbye!")
        break
    print(f"You entered: {cmd}")
```
Calling `.strip().lower()` guarantees `"  Q "`, `"Quit"`, and `"quit"` all exit cleanly!

### 1.2 Rejecting blank input with `continue`
```python
while True:
    text = input("Ticket ('q' to quit): ").strip()
    if text.lower() == "q":
        break
    if text == "":
        print("Blank input ignored.")
        continue
    print(f"Accepted: {text}")
```
Because `while True:` has no counter, `continue` safely jumps straight back to `input(...)` for another try.

### 1.3 Safe numeric input with `.isdigit()` (zero `try`/`except`!)
Calling `int("abc")` crashes your program with `ValueError`. Check `.isdigit()` **first**:
```python
print("3".isdigit())    # True
print("abc".isdigit())  # False
print("-2".isdigit())   # False ('-' is not a digit!)
print("".isdigit())     # False (empty string!)
```
Output:
```text
True
False
False
False
```
Then convert with `int(...)` **only inside** `if retries_raw.isdigit():`, and check bounds (`1 <= max_retries <= 5`):
```python
retries_raw = "4"
if retries_raw.isdigit():
    max_retries = int(retries_raw)
    if 1 <= max_retries <= 5:
        print(f"Valid retries: {max_retries}")
```
Output:
```text
Valid retries: 4
```

---

## Part 2: Agentic AI Connection

Interactive AI agents (chatbots, coding assistants, triage shells) run a **multi-turn session loop** (`while True:`):
1. Wait for operator input.
2. Exit cleanly on `'q'` or `'quit'` and print a session summary.
3. Refuse blank/whitespace tickets before wasting an agent call.
4. Validate numeric parameters (like `max_retries` between `1` and `5`) so bad input like `"abc"`, `"0"`, or `"-2"` can never crash the shell or create a runaway loop!

Notice how **Module 04 ends by unifying Phase 1**:
- **Module 01:** `input()`, `int()`, counters, `print()`
- **Module 02:** `.strip()`, `.lower()`, f-strings, `!r`
- **Module 03:** `if`/`elif`/`else`, `in`, `or`, chained `1 <= x <= 5`
- **Module 04:** `while True:`, `break`, `continue`, accumulators!

---

## Part 3: Line-by-Line Walkthrough of `example_20.py`

1. **Banner & counters:** Prints instructions and initializes `tickets_handled = 0` and `invalid_inputs = 0` before the loop.
2. **Outer `while True:` loop:** Keeps the session alive across as many tickets as the user enters.
3. **Read & strip:** `ticket = raw_ticket.strip()` removes leading/trailing spaces and newlines.
4. **Exit check:** `if ticket.lower() == "q" or ticket.lower() == "quit":` prints exit text and breaks out of the outer loop.
5. **Blank ticket check:** `if ticket == "":` increments `invalid_inputs += 1`, prints `[WARN]`, and calls `continue` to re-prompt immediately.
6. **Inner `while True:` validation loop (lines 25–32):**
   - Reads `retries_raw = input("Max retries (1-5): ").strip()`.
   - Only calls `int(retries_raw)` *after* `retries_raw.isdigit()` returns `True`!
   - Breaks out of the **inner** loop only if `1 <= max_retries <= 5`.
   - Otherwise increments `invalid_inputs += 1`, prints `[WARN]`, and re-asks.
7. **Classification:** Routes `lower_ticket` into `"critical"` (`503`/`outage`), `"billing"` (`invoice`/`refund`), or `"general"`.
8. **Record & print:** Increments `tickets_handled += 1` and logs `[ACCEPTED]`.
9. **Session summary:** After quitting the outer loop, prints total tickets handled and invalid inputs rejected.

### Piped Test Input Trace (`printf '\n   \n503 checkout\nabc\n0\n3\nInvoice #7\n2\nq\n'`)

| Input line | Which loop handles it? | Action | `tickets_handled` | `invalid_inputs` |
| :--- | :--- | :--- | :---: | :---: |
| `""` (empty) | Outer | Warn blank + `continue` | `0` | `1` |
| `"   "` | Outer | Stripped to `""`, warn + `continue` | `0` | `2` |
| `"503 checkout"` | Outer | Valid ticket -> enter inner loop | `0` | `2` |
| `"abc"` | Inner | `.isdigit()` is `False` -> warn | `0` | `3` |
| `"0"` | Inner | `1 <= 0 <= 5` is `False` -> warn | `0` | `4` |
| `"3"` | Inner | Valid! -> `break` inner loop, accept #1 | `1` | `4` |
| `"Invoice #7"` | Outer | Valid ticket -> enter inner loop | `1` | `4` |
| `"2"` | Inner | Valid! -> `break` inner loop, accept #2 | `2` | `4` |
| `"q"` | Outer | Exit -> `break` outer loop | `2` | `4` |

### Exact Output of `example_20.py` (with the piped input above)

```text
=== Triage Shell (type 'q' or 'quit' to exit) ===

Ticket (or 'q' to quit): [WARN] Blank ticket ignored. Please enter a description.

Ticket (or 'q' to quit): [WARN] Blank ticket ignored. Please enter a description.

Ticket (or 'q' to quit): Max retries (1-5): [WARN] Please enter a whole number from 1 to 5.
Max retries (1-5): [WARN] Please enter a whole number from 1 to 5.
Max retries (1-5): [ACCEPTED] #1 | category=critical | max_retries=3 | text='503 checkout'

Ticket (or 'q' to quit): Max retries (1-5): [ACCEPTED] #2 | category=billing | max_retries=2 | text='Invoice #7'

Ticket (or 'q' to quit): Exiting triage shell.

=== Session Summary: 2 ticket(s) handled, 4 invalid input(s) rejected ===
```

*(Note: when you run `example_20.py` interactively in your terminal, the text you type appears right after each prompt before the newline.)*

---

## Part 4: Common Errors & How to Fix Them

### 1. Calling `int()` before `.isdigit()` -> `ValueError`
```python
retries = int(input("Max retries (1-5): "))  # user types 'abc'
```
Error: `ValueError: invalid literal for int() with base 10: 'abc'`  
**Fix:** Check `if retries_raw.isdigit():` *before* calling `int(retries_raw)`.

### 2. The classic `ticket.lower() == "q" or "quit"` trap!
```python
if ticket.lower() == "q" or "quit":  # BUG: "quit" is ALWAYS truthy!
    break
```
**Symptom:** *Every* ticket exits the loop immediately!  
**Fix:** Compare both sides explicitly: `if ticket.lower() == "q" or ticket.lower() == "quit":`.

### 3. `while True:` with no `break`
If you forget an exit command check, the session traps the user forever until they press `Ctrl + C`.  
**Fix:** Always write the exit condition (`'q'`/`'quit'` -> `break`) first inside `while True:`.

### 4. Forgetting `.strip()` on `input()`
If the user presses Space before `'q'` (`" q "`) or presses Space then Enter (`"   "`), `ticket == "q"` is `False` and `ticket == ""` is `False`!  
**Fix:** Always `.strip()` user input immediately.

---

## Part 5: Quick Check Quiz

1. Why is `while True:` NOT a bug in an interactive CLI shell?
2. What does `"abc".isdigit()` return? What about `"-2".isdigit()`?
3. What is wrong with writing `if ticket.lower() == "q" or "quit":`?
4. When you `break` out of the inner `max_retries` loop in `example_20.py`, does the whole program exit?
5. Why do we check `1 <= max_retries <= 5` *after* `if retries_raw.isdigit():`?

<details>
<summary><b>Click to reveal answers</b></summary>

1. Because it has an intentional exit condition (`if ticket.lower() == "q" or ticket.lower() == "quit": break`) so the user controls when the session ends.
2. Both return `False` (`"abc"` has letters; `"-2"` contains `'-'`, which is not a digit).
3. Python evaluates `"quit"` by itself as truthy, so the condition is *always* `True` and exits on every input!
4. No — `break` exits only the inner validation loop, then the outer loop classifies the ticket and prompts for the next one.
5. So `"0"` and `"9"` (which pass `.isdigit()`) are still rejected for being outside the safe `1`–`5` range.

</details>

### Mini Extension Challenge
Add a `'help'` command to `example_20.py` that prints usage instructions (`Enter a ticket description, then choose 1-5 retries, or type 'q' to quit.`) and uses `continue` without increasing `tickets_handled` or `invalid_inputs`.

---

## Run Commands

```bash
# Run interactively (type 'q' or 'quit' to exit)
python3 module_04_loops_and_step_guards/lessons/lesson_20_interactive_cli_loops/example_20.py

# Quick non-interactive test using piped stdin
printf '\n   \n503 checkout\nabc\n0\n3\nInvoice #7\n2\nq\n' | python3 module_04_loops_and_step_guards/lessons/lesson_20_interactive_cli_loops/example_20.py

# Run exercise & reference solution (instant automated checks)
python3 module_04_loops_and_step_guards/lessons/lesson_20_interactive_cli_loops/exercise_20.py
python3 module_04_loops_and_step_guards/lessons/lesson_20_interactive_cli_loops/solution_20.py
```
