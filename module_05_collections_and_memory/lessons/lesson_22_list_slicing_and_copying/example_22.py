# Lesson 22 Example: List Slicing, Copying & .join()
# Agentic AI Tie-In: Sliding-window context with pinned system prompt

MAX_RECENT = 3
history = [
    "[SYSTEM] Be concise and safe.",
    "user: Hi",
    "assistant: Hello! How can I help?",
    "user: Checkout returns 503",
    "assistant: Checking api-gateway status",
    "user: Any update yet?",
]

print(f"Full history length: {len(history)} messages")

# 1. Shared reference (aliasing) vs independent copy
alias_view = history
safe_copy = history.copy()
safe_copy.append("assistant: Working on rollback")

print(f"Original length after safe_copy.append: {len(history)}")
print(f"Alias still points to same list: {alias_view is history}")
print(f"Safe copy is a separate list   : {safe_copy is not history}")

# 2. The -0: trap!
# In Python, -0 equals 0, so history[-0:] returns the ENTIRE list!
window_size = 0
print(f"\nTRAP history[-0:] length: {len(history[-window_size:])}")

# 3. Safe sliding window with pinned system prompt
if window_size > 0:
    recent = history[1:][-window_size:]
else:
    recent = []
print(f"SAFE window (size 0)    : {recent}")

# 4. Chained slice for the last 3 non-system messages + pinned system prompt
pinned_window = [history[0]] + history[1:][-MAX_RECENT:]
print(f"\nPinned window ({len(pinned_window)} messages):")
print(" | ".join(pinned_window))

# 5. Another copy style: list(history)
cloned_again = list(history)
cloned_again[1] = "user: [REDACTED]"
print(f"\nOriginal index 1 untouched: {history[1]!r}")
print(f"Cloned index 1 changed    : {cloned_again[1]!r}")
