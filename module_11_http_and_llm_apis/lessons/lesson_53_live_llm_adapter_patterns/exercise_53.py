# Lesson 53 Exercise: Live LLM Adapter Patterns
# Complete each # TODO function using only Python stdlib (no httpx import needed).
# Run this file until every check at the bottom prints [PASS]!

from dataclasses import dataclass, field
import json


@dataclass(frozen=True)
class ToolCall:
    call_id: str
    name: str
    arguments: dict[str, object]


@dataclass(frozen=True)
class LLMResponse:
    provider: str
    text: str
    tool_calls: tuple[ToolCall, ...] = field(default_factory=tuple)
    total_tokens: int = 0


# --- Task 1: Parse JSON tool-call arguments safely ---
def parse_tool_arguments(raw_args: str | dict[str, object]) -> dict[str, object]:
    """Return a dict whether raw_args is already a dict or a JSON string."""
    # TODO: If dict, return a copy. If str, json.loads it and verify the result is a dict
    # (raise ValueError otherwise). Raise ValueError for any other type.
    return {}


# --- Task 2: Normalize an OpenAI-shaped payload ---
def normalize_openai(payload: dict[str, object]) -> LLMResponse:
    """Extract text, tool_calls, and total_tokens from an OpenAI-shaped dict."""
    # TODO: Read payload["choices"][0]["message"], parse each tool_call's
    # function.name and function.arguments via parse_tool_arguments, and sum
    # usage.prompt_tokens + usage.completion_tokens.
    return LLMResponse(provider="unimplemented", text="")


# --- Task 3: Normalize a Gemini-shaped payload ---
def normalize_gemini(payload: dict[str, object]) -> LLMResponse:
    """Extract text, functionCall tool_calls, and total_tokens from a Gemini-shaped dict."""
    # TODO: Loop payload["candidates"][0]["content"]["parts"], collecting "text"
    # and "functionCall" entries, and sum promptTokenCount + candidatesTokenCount.
    return LLMResponse(provider="unimplemented", text="")


# --- Task 4: Pick an adapter by provider name ---
def normalize_any(provider: str, payload: dict[str, object]) -> LLMResponse:
    """Dispatch payload to normalize_openai or normalize_gemini; raise ValueError otherwise."""
    # TODO: Use a dispatch dict mapping "openai" and "gemini" to the functions above.
    return LLMResponse(provider="unimplemented", text="")


# ================= CHECKS (do not edit below) =================
print("=== Lesson 53 Exercise Checks ===")

a1 = parse_tool_arguments('{"city": "Pune"}')
a2 = parse_tool_arguments({"city": "Delhi"})
if not a1:
    print("[TODO] Task 1: parse_tool_arguments returned empty dict.")
elif a1 == {"city": "Pune"} and a2 == {"city": "Delhi"}:
    try:
        parse_tool_arguments("[1, 2, 3]")
        print("[FAIL] Task 1: expected ValueError for non-dict JSON.")
    except ValueError:
        print("[PASS] Task 1: parse_tool_arguments handled str, dict, and rejected non-dict JSON.")
else:
    print(f"[FAIL] Task 1: a1={a1!r}, a2={a2!r}.")

openai_sample = {
    "choices": [
        {
            "message": {
                "content": "Calling tool.",
                "tool_calls": [
                    {
                        "id": "call_9",
                        "function": {"name": "lookup_order", "arguments": '{"order_id": "A-42"}'},
                    }
                ],
            }
        }
    ],
    "usage": {"prompt_tokens": 12, "completion_tokens": 6},
}
res_o = normalize_openai(openai_sample)
if res_o.provider == "unimplemented":
    print("[TODO] Task 2: normalize_openai not implemented yet.")
elif (
    res_o.provider == "openai"
    and res_o.text == "Calling tool."
    and res_o.total_tokens == 18
    and res_o.tool_calls == (ToolCall("call_9", "lookup_order", {"order_id": "A-42"}),)
):
    print("[PASS] Task 2: normalize_openai produced the exact LLMResponse.")
else:
    print(f"[FAIL] Task 2: got {res_o!r}.")

gemini_sample = {
    "candidates": [
        {
            "content": {
                "parts": [
                    {"text": "All good."},
                    {"functionCall": {"name": "ping", "args": {"host": "api"}}},
                ]
            }
        }
    ],
    "usageMetadata": {"promptTokenCount": 10, "candidatesTokenCount": 5},
}
res_g = normalize_gemini(gemini_sample)
if res_g.provider == "unimplemented":
    print("[TODO] Task 3: normalize_gemini not implemented yet.")
elif (
    res_g.provider == "gemini"
    and res_g.text == "All good."
    and res_g.total_tokens == 15
    and len(res_g.tool_calls) == 1
    and res_g.tool_calls[0].name == "ping"
    and res_g.tool_calls[0].arguments == {"host": "api"}
):
    print("[PASS] Task 3: normalize_gemini produced the exact LLMResponse.")
else:
    print(f"[FAIL] Task 3: got {res_g!r}.")

dispatched = normalize_any("openai", openai_sample)
if dispatched.provider == "unimplemented":
    print("[TODO] Task 4: normalize_any not implemented yet.")
elif dispatched == res_o:
    try:
        normalize_any("unknown-provider", {})
        print("[FAIL] Task 4: expected ValueError for unknown provider.")
    except ValueError:
        print("[PASS] Task 4: normalize_any dispatched correctly and rejected unknown providers.")
else:
    print(f"[FAIL] Task 4: got {dispatched!r}.")
