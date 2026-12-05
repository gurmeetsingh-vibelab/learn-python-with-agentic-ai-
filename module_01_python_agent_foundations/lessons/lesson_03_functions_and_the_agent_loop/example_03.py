"""Lesson 03 Example: Python Functions -> Modular Think-Act-Observe (ReAct) Loop.

WHAT WE ARE BUILDING:
1. Part A demonstrates how Python functions (`def`) accept required and default parameters,
   compute a result, and hand it back with `return` (including keyword argument overrides).
2. Part B builds a modular **ReAct (Think -> Act -> Observe)** agent from small, single-purpose
   functions that investigate why `billing-api` is failing across multiple steps.

HOW THE REACT LOOP WORKS HERE:
- Step 1 (Think -> Act -> Observe): Sees `"billing"` in goal -> calls `check_health("billing-api")`
  -> observes `"degraded (503 errors: 12%)"`.
- Step 2 (Think -> Act -> Observe): Sees `"degraded"` in observation 1 -> calls
  `check_deploy("billing-api")` -> observes `"v2.14.0 deployed 10m ago by ci-bot"`.
- Step 3 (Think -> Finish): Combines both observations into a final answer and returns early!

Run this file:
    python module_01_python_agent_foundations/lessons/lesson_03_functions_and_the_agent_loop/example_03.py
"""


# ------------------------------------------------------------------
# PART A: Simple Python Function Basics (Parameters, Defaults, Return)
# ------------------------------------------------------------------
def calculate_discounted_price(price: float, discount_percent: int = 10) -> float:
    """Return final price after applying `discount_percent` (defaults to 10 if omitted).

    Syntax notes:
    - `price: float` is required; `discount_percent: int = 10` is optional (has `= 10`).
    - `return` sends the computed float back to the caller (unlike `print()`, which returns None).
    """
    discount_amount = price * (discount_percent / 100)
    return price - discount_amount


# ------------------------------------------------------------------
# PART B: Functions as Agent Tools & The ReAct Loop
# ------------------------------------------------------------------
def tool_check_service_health(service_name: str) -> str:
    """Check current health status for a named microservice.

    In agent frameworks (Gemini, OpenAI, FastMCP), this docstring and parameter type
    (`service_name: str`) are sent to the LLM so it knows when and how to call this tool.
    """
    # Mini dictionary preview (covered deeply in Lesson 05): maps service name -> health string.
    statuses = {
        "auth-api": "healthy (latency=18ms)",
        "billing-api": "degraded (503 errors: 12%)",
    }
    # `.get(key, fallback)` safely returns the fallback string if `service_name` is missing.
    return statuses.get(service_name, f"unknown service '{service_name}'")


def tool_get_recent_deploy(service_name: str) -> str:
    """Fetch the latest deployment version and author for a service."""
    if service_name == "billing-api":
        return "v2.14.0 deployed 10m ago by ci-bot"
    return "no recent deployments"


def reason_next_step(goal: str, observations: list[str]) -> tuple[str, str]:
    """Simulated LLM 'Think' step returning a 2-item tuple `(action_type, argument)`.

    `-> tuple[str, str]` means this function packs two strings together inside `(a, b)`
    so the caller can unpack them in one line (`action, arg = reason_next_step(...)`).
    """
    if len(observations) == 0 and "billing" in goal.lower():
        return ("check_health", "billing-api")
    if len(observations) == 1 and "degraded" in observations[0]:
        return ("check_deploy", "billing-api")
    # `" | ".join(list)` glues every string in `observations` together with `" | "` between them.
    summary = " | ".join(observations)
    return ("final_answer", f"Investigation complete: {summary}")


def execute_tool(tool_name: str, arg: str) -> str:
    """'Act' step: dispatch `tool_name` to the matching helper function and return its text.

    Notice it returns a readable `"ERROR: Unknown tool ..."` string instead of crashing.
    """
    if tool_name == "check_health":
        return tool_check_service_health(arg)
    if tool_name == "check_deploy":
        return tool_get_recent_deploy(arg)
    return f"ERROR: Unknown tool '{tool_name}'"


def run_agent(goal: str, max_steps: int = 5) -> str:
    """Run the Think -> Act -> Observe loop until a final answer or `max_steps`."""
    observations: list[str] = []  # Empty list that accumulates tool results step by step

    # `range(1, max_steps + 1)` includes `max_steps` (`1, 2, 3, 4, 5`).
    for step in range(1, max_steps + 1):
        # 1. THINK: Tuple unpacking splits the returned `(action_type, argument)` into 2 variables.
        action, arg = reason_next_step(goal, observations)
        print(f"[Step {step}] Think -> action={action}, arg={arg}")

        if action == "final_answer":
            return arg  # Exits `run_agent()` immediately with the completed answer

        # 2. ACT: Call the chosen tool function and capture its `return` string.
        observation = execute_tool(action, arg)

        # 3. OBSERVE: `.append()` adds `observation` to the end of `observations` for the next Think step.
        print(f"[Step {step}] Observe -> {observation}")
        observations.append(observation)

    return "Stopped: max_steps reached without a final answer."


def main() -> None:
    print("=== PART A: SIMPLE FUNCTION DEMO ===")
    print(f"$100 with default 10% off -> ${calculate_discounted_price(100.0):.2f}")
    # Passing `discount_percent=25` by name is a keyword argument overriding the default `10`.
    print(f"$100 with 25% off -> ${calculate_discounted_price(100.0, discount_percent=25):.2f}\n")

    print("=== PART B: MODULAR REACT AGENT LOOP ===")
    answer = run_agent("Investigate why billing is failing right now")
    print("\nFINAL AGENT RESPONSE:")
    print(answer)


if __name__ == "__main__":
    main()
