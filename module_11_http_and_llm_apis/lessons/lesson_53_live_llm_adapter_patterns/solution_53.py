# Lesson 53 Solution: Live LLM Adapter Patterns
# Reference solution using only Python stdlib (no httpx import needed).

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
    if isinstance(raw_args, dict):
        return dict(raw_args)
    if isinstance(raw_args, str):
        parsed = json.loads(raw_args)
        if not isinstance(parsed, dict):
            raise ValueError(f"Expected JSON object (dict), got {type(parsed).__name__}")
        return parsed
    raise ValueError(f"Unsupported argument type: {type(raw_args).__name__}")


# --- Task 2: Normalize an OpenAI-shaped payload ---
def normalize_openai(payload: dict[str, object]) -> LLMResponse:
    """Extract text, tool_calls, and total_tokens from an OpenAI-shaped dict."""
    message = payload["choices"][0]["message"]
    calls = tuple(
        ToolCall(
            call_id=str(item["id"]),
            name=str(item["function"]["name"]),
            arguments=parse_tool_arguments(item["function"].get("arguments", "{}")),
        )
        for item in message.get("tool_calls", [])
    )
    usage = payload.get("usage", {})
    total = int(usage.get("prompt_tokens", 0)) + int(usage.get("completion_tokens", 0))
    return LLMResponse(
        provider="openai",
        text=str(message.get("content") or ""),
        tool_calls=calls,
        total_tokens=total,
    )


# --- Task 3: Normalize a Gemini-shaped payload ---
def normalize_gemini(payload: dict[str, object]) -> LLMResponse:
    """Extract text, functionCall tool_calls, and total_tokens from a Gemini-shaped dict."""
    parts = payload["candidates"][0]["content"]["parts"]
    texts: list[str] = []
    calls: list[ToolCall] = []
    for idx, part in enumerate(parts, start=1):
        if "text" in part:
            texts.append(str(part["text"]))
        elif "functionCall" in part:
            fc = part["functionCall"]
            calls.append(
                ToolCall(
                    call_id=f"gem-{idx}",
                    name=str(fc["name"]),
                    arguments=parse_tool_arguments(fc.get("args", {})),
                )
            )
    usage = payload.get("usageMetadata", {})
    total = int(usage.get("promptTokenCount", 0)) + int(usage.get("candidatesTokenCount", 0))
    return LLMResponse(
        provider="gemini",
        text="".join(texts),
        tool_calls=tuple(calls),
        total_tokens=total,
    )


# --- Task 4: Pick an adapter by provider name ---
ADAPTERS = {
    "openai": normalize_openai,
    "gemini": normalize_gemini,
}


def normalize_any(provider: str, payload: dict[str, object]) -> LLMResponse:
    """Dispatch payload to normalize_openai or normalize_gemini; raise ValueError otherwise."""
    if provider not in ADAPTERS:
        raise ValueError(f"Unsupported provider: {provider!r}")
    return ADAPTERS[provider](payload)


# ================= CHECKS =================
print("=== Lesson 53 Solution Checks ===")

a1 = parse_tool_arguments('{"city": "Pune"}')
a2 = parse_tool_arguments({"city": "Delhi"})
if a1 == {"city": "Pune"} and a2 == {"city": "Delhi"}:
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
if (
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
if (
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
if dispatched == res_o:
    try:
        normalize_any("unknown-provider", {})
        print("[FAIL] Task 4: expected ValueError for unknown provider.")
    except ValueError:
        print("[PASS] Task 4: normalize_any dispatched correctly and rejected unknown providers.")
else:
    print(f"[FAIL] Task 4: got {dispatched!r}.")
