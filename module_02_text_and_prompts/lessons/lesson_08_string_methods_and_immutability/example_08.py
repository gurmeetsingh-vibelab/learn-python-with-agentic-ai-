# Lesson 08: String Methods and Immutability
# Agentic AI tie-in: cleaning messy customer emails and support tickets

raw_email = "   Alice.PATEL@Example.COM   \n"
raw_ticket = "  URGENT: error on login page!! ERROR 503 during checkout.  "

# 1. Immutability: calling a method NEVER changes the original string
raw_email.lower()
print("Original email unchanged:", raw_email)

# 2. Removing outer whitespace: .strip(), .lstrip(), .rstrip()
left_clean = raw_email.lstrip()
right_clean = raw_email.rstrip()
clean_email = raw_email.strip().lower()
print("After lstrip length:", len(left_clean))
print("After rstrip length:", len(right_clean))
print("Cleaned email:", clean_email)

# 3. Changing case: .lower(), .upper(), .title()
agent_display = "tier one helper".title()
status_badge = "open".upper()
print("Agent display:", agent_display)
print("Status badge:", status_badge)

# 4. Replacing text and chaining methods left-to-right
clean_ticket = (
    raw_ticket
    .strip()
    .lower()
    .replace("!!", ".")
    .replace("urgent:", "[priority]")
)
print("Cleaned ticket:", clean_ticket)

# 5. Inspecting strings: .startswith(), .endswith(), .count()
is_priority = clean_ticket.startswith("[priority]")
ends_with_period = clean_ticket.endswith(".")
error_mentions = clean_ticket.count("error")

print("Starts with [priority]:", is_priority)
print("Ends with period:", ends_with_period)
print("Mentions of 'error':", error_mentions)
