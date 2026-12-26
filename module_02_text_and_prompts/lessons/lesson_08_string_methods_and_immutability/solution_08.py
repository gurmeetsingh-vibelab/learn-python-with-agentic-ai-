# Solution 08: String Methods and Immutability
# Uses ONLY concepts from Lessons 01–08 (zero forward references).

raw_email = "   Dev.KUMAR@Acme.ORG  \t\n"
raw_agent = "  billing triage bot  "
raw_body = "  ERROR: invoice missing. Please fix this error ASAP!  "

# Task 1: Strip outer whitespace/newlines, then lowercase the email
clean_email = raw_email.strip().lower()

# Task 2: Strip spaces, then title-case the agent name
clean_agent = raw_agent.strip().title()

# Task 3: Clean and normalize the body text left-to-right
clean_body = raw_body.strip().lower().replace("asap!", "soon.")

# Task 4: Check prefix and suffix on the normalized string
starts_with_error = clean_body.startswith("error:")
ends_with_soon = clean_body.endswith("soon.")

# Task 5: Count occurrences of "error" in the lowercased body
error_count = clean_body.count("error")

print("Email:", clean_email)
print("Agent:", clean_agent)
print("Body:", clean_body)
print("Starts with 'error:':", starts_with_error)
print("Ends with 'soon.':", ends_with_soon)
print("Count of 'error':", error_count)
print("Original raw_email still messy? Length:", len(raw_email))
