# Lesson 27 Exercise: Defining Functions
# Complete each function below using ONLY Modules 01-05 plus def, docstrings, and return.
# Replace each placeholder return value with your implementation.


def format_tool_doc(tool_name, summary):
    """Return '[TOOL] <name>: <summary>' after stripping whitespace, or '' if either is blank."""
    # TODO: Strip both tool_name and summary.
    # If either is empty (""), return "".
    # Otherwise return f"[TOOL] {clean_name}: {clean_summary}".
    return ""


def check_error_code(message):
    """Return 'critical' for 503/500, 'warning' for 429, or None if no known code is found."""
    # TODO: Check message for "503" or "500" -> return "critical".
    # Check for "429" -> return "warning".
    # Otherwise return None.
    return "__TODO__"


def estimate_prompt_tokens(system_prompt, user_prompt):
    """Return the estimated token count for combined system + user prompts (len // 4)."""
    # TODO: Return (len(system_prompt) + len(user_prompt)) // 4
    return -1


def print_banner(agent_name):
    """Print '=== <agent_name> ===' and return None."""
    # TODO: Print f"=== {agent_name} ===" and return None (or omit return).
    return "__TODO__"


# ================= CHECKS (do not edit below) =================
print("=== Lesson 27 Exercise Checks ===")

doc_ok = format_tool_doc("  check_health ", " Check service status ")
doc_blank = format_tool_doc("check_health", "   ")
if doc_ok == "" and doc_blank == "":
    print("[TODO] Task 1: format_tool_doc still returns placeholder ''.")
elif doc_ok == "[TOOL] check_health: Check service status" and doc_blank == "":
    print("[PASS] Task 1: format_tool_doc strips inputs and rejects blanks.")
else:
    print(f"[FAIL] Task 1: got doc_ok={doc_ok!r}, doc_blank={doc_blank!r}.")

err_crit = check_error_code("HTTP 503 gateway outage")
err_warn = check_error_code("Rate limit 429 hit")
err_none = check_error_code("All systems healthy")
if err_crit == "__TODO__":
    print("[TODO] Task 2: check_error_code still returns placeholder.")
elif err_crit == "critical" and err_warn == "warning" and err_none is None:
    print("[PASS] Task 2: check_error_code returns 'critical', 'warning', and None.")
else:
    print(f"[FAIL] Task 2: got crit={err_crit!r}, warn={err_warn!r}, none={err_none!r}.")

tok = estimate_prompt_tokens("You are a helper.", "Check checkout!")
if tok == -1:
    print("[TODO] Task 3: estimate_prompt_tokens still returns placeholder -1.")
elif tok == 8:
    print("[PASS] Task 3: estimate_prompt_tokens returned 8 tokens.")
else:
    print(f"[FAIL] Task 3: expected 8, got {tok}.")

banner_res = print_banner("TriageBot")
if banner_res == "__TODO__":
    print("[TODO] Task 4: print_banner still returns placeholder.")
elif banner_res is None and print_banner.__doc__:
    print("[PASS] Task 4: print_banner prints without returning a value (None) and has a docstring.")
else:
    print(f"[FAIL] Task 4: expected None return and docstring; got {banner_res!r}.")
