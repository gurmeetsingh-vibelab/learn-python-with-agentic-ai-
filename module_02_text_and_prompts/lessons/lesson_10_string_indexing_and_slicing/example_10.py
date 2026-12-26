# Lesson 10: String Indexing and Slicing
# Agentic AI tie-in: truncating oversized user messages safely to a character budget

# 1. Zero-based positive indexing [0] and negative indexing [-1]
ticket_header = "TKT-2048 | Checkout error 503"
first_char = ticket_header[0]
last_char = ticket_header[-1]
print(f"Header: {ticket_header}")
print(f"First char: {first_char!r} | Last char: {last_char!r}")

# 2. Slicing [start:stop] and omitted bounds [:N], [N:]
ticket_id = ticket_header[0:8]
prefix_short = ticket_header[:3]
summary_part = ticket_header[11:]
print(f"Ticket ID: {ticket_id}")
print(f"Prefix: {prefix_short} | Summary: {summary_part}")

# 3. Finding a marker position with .find() and slicing from it
bar_index = ticket_header.find("|")
after_bar = ticket_header[bar_index + 2:]
missing_index = ticket_header.find("REFUND")
print(f"'|' found at index: {bar_index}")
print(f"Text after '| ': {after_bar}")
print(f"'REFUND' found at index: {missing_index} (-1 means not found)")

# 4. Step slicing [::2] and reversing [::-1]
code_sample = "A1B2C3D4"
every_other = code_sample[::2]
reversed_code = code_sample[::-1]
print(f"Original: {code_sample} | Every 2nd: {every_other} | Reversed: {reversed_code}")

# 5. Truncating an oversized user message safely to a character budget
oversized_message = (
    "Hello support team, our production API gateway keeps returning HTTP 503 "
    "errors after the morning deploy and customers cannot log in to billing."
)
max_chars = 60
safe_preview = oversized_message[:max_chars] + "..."
print(f"\nOriginal length: {len(oversized_message)} chars")
print(f"Budget: {max_chars} chars")
print(f"Safe preview: {safe_preview}")
print(f"Preview length: {len(safe_preview)} chars")
