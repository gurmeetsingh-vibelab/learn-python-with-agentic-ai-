# Exercise 06: Strings, Quotes, and Escape Characters
# Complete each TODO using ONLY concepts from Lessons 01–06 (no f-strings, no +, no methods).

# TODO 1: Create a double-quoted string containing an apostrophe:
#         I can't open the billing dashboard.
ticket_message = ""

# TODO 2: Create a single-line string using \n and \t so it prints as:
#         Ticket Summary:
#         	Status: "OPEN"
#         	Code: 503
#         (Use \" for the double quotes around OPEN.)
summary_line = ""

# TODO 3: Create a RAW string (prefix r) holding this exact Windows log path:
#         C:\new_agents\traces\run_06.log
log_path = ""

# TODO 4: Create a double-quoted string holding this exact JSON snippet:
#         {"tool": "lookup_user", "retry": false}
#         (Use \" to escape the inner double quotes.)
json_snippet = ""

# TODO 5: Create a triple-quoted multi-line system prompt containing these exact 3 lines:
#         You are a triage assistant.
#         Always respond in JSON.
#         Include "reason" in your reply.
system_prompt = ""

print("Ticket message:", ticket_message)
print(summary_line)
print("Log path:", log_path)
print("JSON snippet:", json_snippet)
print(system_prompt)

# === AUTO-CHECK (Uses 'if' — taught in Module 03!) ===
expected_ticket = "I can't open the billing dashboard."
expected_summary = "Ticket Summary:\n\tStatus: \"OPEN\"\n\tCode: 503"
expected_path = "C:\\new_agents\\traces\\run_06.log"
expected_json = "{\"tool\": \"lookup_user\", \"retry\": false}"
expected_system = "You are a triage assistant.\nAlways respond in JSON.\nInclude \"reason\" in your reply."

print("\n--- AUTO-CHECK RESULTS ---")
if ticket_message == "":
    print("[TODO] Task 1: ticket_message")
elif ticket_message == expected_ticket:
    print("[PASS] Task 1: ticket_message")
else:
    print("[FAIL] Task 1: expected ->", expected_ticket)

if summary_line == "":
    print("[TODO] Task 2: summary_line")
elif summary_line == expected_summary:
    print("[PASS] Task 2: summary_line")
else:
    print("[FAIL] Task 2: expected ->", repr(expected_summary))

if log_path == "":
    print("[TODO] Task 3: log_path")
elif log_path == expected_path:
    print("[PASS] Task 3: log_path")
else:
    print("[FAIL] Task 3: expected ->", expected_path)

if json_snippet == "":
    print("[TODO] Task 4: json_snippet")
elif json_snippet == expected_json:
    print("[PASS] Task 4: json_snippet")
else:
    print("[FAIL] Task 4: expected ->", expected_json)

if system_prompt == "":
    print("[TODO] Task 5: system_prompt")
elif system_prompt == expected_system:
    print("[PASS] Task 5: system_prompt")
else:
    print("[FAIL] Task 5: expected ->", repr(expected_system))
