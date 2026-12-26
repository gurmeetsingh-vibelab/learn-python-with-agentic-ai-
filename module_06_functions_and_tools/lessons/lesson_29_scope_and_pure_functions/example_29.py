# Lesson 29 Example: Scope & Pure Functions for Predictable Agent Tools
# Uses only concepts from Modules 01-05 plus Lessons 27-29.

# Global CONSTANT (UPPER_CASE): safe to READ, never reassigned inside functions.
DEFAULT_MAX_STEPS = 4

# Mutable global counter: shown ONLY to contrast why global mutation causes bugs.
global_step_counter = 0


def unsafe_next_step():
    """SIDE-EFFECT / ANTI-PATTERN: mutates global state behind the caller's back."""
    global global_step_counter
    global_step_counter += 1
    return global_step_counter


def pure_next_step(current_step, max_steps):
    """PURE: computes next step state using ONLY its inputs."""
    next_count = current_step + 1
    label = f"Step {next_count}/{max_steps}"  # local variable: invisible outside
    if next_count >= max_steps:
        return (next_count, label, "limit_reached")
    return (next_count, label, "continue")


def pure_append_memory(memory_list, entry):
    """PURE: returns a NEW list without mutating the caller's memory_list."""
    return memory_list + [entry]


# 1. Why hidden global mutation breaks replayability
print("=== Unsafe Global Mutation (Hard to Replay) ===")
print("Call 1:", unsafe_next_step())
print("Call 2:", unsafe_next_step())
print("Global counter is now:", global_step_counter)
print()

# 2. Pure function: identical inputs ALWAYS produce identical outputs
print("=== Pure Explicit-State Function (Replayable) ===")
run_a = pure_next_step(1, DEFAULT_MAX_STEPS)
run_b = pure_next_step(1, DEFAULT_MAX_STEPS)
print("Replay A:", run_a)
print("Replay B:", run_b)
print("Identical?", run_a == run_b)
print()

# 3. Pure list update: caller's original memory stays intact
print("=== Pure Memory Update (No Hidden List Mutation) ===")
original_memory = ["sys: You are a support agent."]
updated_memory = pure_append_memory(original_memory, "user: Checkout returns 503")
print("Original:", original_memory)
print("Updated :", updated_memory)
