"""Lesson 03 Example: Python Functions -> Modular Think-Act-Observe (ReAct) Loop.

What this script demonstrates:
- Part A: Defining a function (`def`), default parameters, keyword arguments, and `return`.
- Part B: Functions as AI agent tools (`tool_*`), tuple return values & unpacking,
          dictionary `.get()` lookup, `" | ".join(...)`, and the ReAct loop.

Run this file:
    python module_01_python_agent_foundations/lessons/lesson_03_functions_and_the_agent_loop/example_03.py
"""


# ------------------------------------------------------------------
# PART A: Simple Python Function Basics (Parameters, Defaults, Return)
# ------------------------------------------------------------------
def calculate_discounted_price(price: float, discount_percent: int = 10) -> float:
    """Return final price after applying `discount_percent` (defaults to 10 if omitted)."""
    discount_amount = price * (discount_percent / 100)
    return price - discount_amount


# ------------------------------------------------------------------
# PART B: Functions as Agent Tools & The ReAct Loop
# ------------------------------------------------------------------
def tool_check_service_health(service_name: str) -> str:
    """Check current health status for a named microservice (docstring tells an LLM when to use it)."""
    # Mini dictionary preview (deep dive in Lesson 05): maps key -> value
    statuses = {
        "auth-api": "healthy (latency=18ms)",
        "billing-api": "degraded (503 errors: 12%)",
    }
    # `.get(key, fallback)` safely returns the fallback string if `service_name` is missing
    return statuses.get(service_name, f"unknown service '{service_name}'")


def tool_get_recent_deploy(service_name: str) -> str:
    """Fetch the latest deployment version and author for a service."""
    if service_name == "billing-api":
        return "v2.14.0 deployed 10m ago by ci-bot"
    return "no recent deployments"


def reason_next_step(goal: str, observations: list[str]) -> tuple[str, str]:
    """Simulated LLM reasoning step: returns a 2-item tuple `(action_type, argument)`.

    `action_type` is either a tool name or `'final_answer'`.
    """
    if len(observations) == 0 and "billing" in goal.lower():
        return ("check_health", "billing-api")
    if len(observations) == 1 and "degraded" in observations[0]:
        return ("check_deploy", "billing-api")
    # `" | ".join(list)` glues all collected observation strings into one summary string
    summary = " | ".join(observations)
    return ("final_answer", f"Investigation complete: {summary}")


def execute_tool(tool_name: str, arg: str) -> str:
    """Dispatch a tool call by name and return its string observation (never crashes on unknown tools)."""
    if tool_name == "check_health":
        return tool_check_service_health(arg)
    if tool_name == "check_deploy":
        return tool_get_recent_deploy(arg)
    return f"ERROR: Unknown tool '{tool_name}'"


def run_agent(goal: str, max_steps: int = 5) -> str:
    """Run the Think -> Act -> Observe loop until a final answer or `max_steps`."""
    observations: list[str] = []  # Empty list collecting tool outputs across steps

    # `range(1, max_steps + 1)` generates 1, 2, ..., max_steps (inclusive!)
    for step in range(1, max_steps + 1):
        # 1. THINK: Tuple unpacking splits `(action_type, argument)` into two variables
        action, arg = reason_next_step(goal, observations)
        print(f"[Step {step}] Think -> action={action}, arg={arg}")

        if action == "final_answer":
            return arg  # Exits run_agent() immediately with the final answer

        # 2. ACT: Call the chosen tool function and capture its `return` value
        observation = execute_tool(action, arg)

        # 3. OBSERVE: `.append()` saves the tool output so the next Think step can see it
        print(f"[Step {step}] Observe -> {observation}")
        observations.append(observation)

    return "Stopped: max_steps reached without a final answer."


def main() -> None:
    print("=== PART A: SIMPLE FUNCTION DEMO ===")
    print(f"$100 with default 10% off -> ${calculate_discounted_price(100.0):.2f}")
    # `discount_percent=25` is a keyword argument overriding the default `10`
    print(f"$100 with 25% off -> ${calculate_discounted_price(100.0, discount_percent=25):.2f}\n")

    print("=== PART B: MODULAR REACT AGENT LOOP ===")
    answer = run_agent("Investigate why billing is failing right now")
    print("\nFINAL AGENT RESPONSE:")
    print(answer)


if __name__ == "__main__":
    main()
