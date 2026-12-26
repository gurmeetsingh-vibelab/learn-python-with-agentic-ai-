# Solution 06: Strings, Quotes, and Escape Characters
# Uses ONLY concepts from Lessons 01–06 (zero forward references).

# Task 1: Double quotes let the apostrophe sit cleanly without a backslash
ticket_message = "I can't open the billing dashboard."

# Task 2: Escape sequences \n (newline), \t (tab), and \" (literal double quote)
summary_line = "Ticket Summary:\n\tStatus: \"OPEN\"\n\tCode: 503"

# Task 3: Raw string r"..." treats \n, \t, and \r as plain backslash + letter
log_path = r"C:\new_agents\traces\run_06.log"

# Task 4: Escape every inner double quote inside a double-quoted JSON string
json_snippet = "{\"tool\": \"lookup_user\", \"retry\": false}"

# Task 5: Triple quotes preserve line breaks and allow unescaped double quotes
system_prompt = """You are a triage assistant.
Always respond in JSON.
Include "reason" in your reply."""

print("Ticket message:", ticket_message)
print(summary_line)
print("Log path:", log_path)
print("JSON snippet:", json_snippet)
print(system_prompt)
