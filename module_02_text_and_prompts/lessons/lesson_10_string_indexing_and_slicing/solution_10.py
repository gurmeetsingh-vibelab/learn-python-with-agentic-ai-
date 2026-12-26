# Solution 10: String Indexing and Slicing
# Uses ONLY concepts from Lessons 01–10 (zero forward references).

record = "LOG-905 | USER: Please reset my API key immediately because the old laptop was lost."

# Task 1: First character [0] and last character [-1]
first_char = record[0]
last_char = record[-1]

# Task 2: Slice from the start up to (not including) index 7
log_code = record[:7]

# Task 3: Locate "USER: " dynamically and slice everything after it
marker_index = record.find("USER: ")
user_message = record[marker_index + 6:]

# Task 4: Step slice [::2] and full reverse [::-1]
tag = "S1E2C3U4"
letters_only = tag[::2]
reversed_tag = tag[::-1]

# Task 5: Truncate safely to the character budget and append "..."
budget = 32
truncated_message = user_message[:budget] + "..."

print(f"First: {first_char!r} | Last: {last_char!r}")
print(f"Log code: {log_code}")
print(f"Marker index: {marker_index} | User message: {user_message}")
print(f"Letters only: {letters_only} | Reversed: {reversed_tag}")
print(f"Truncated ({len(truncated_message)} chars): {truncated_message}")
