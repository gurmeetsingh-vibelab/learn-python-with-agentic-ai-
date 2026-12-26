"""Lesson 53 Example: Live LLM Adapter Patterns & Normalized Envelopes.

Demonstrates converting OpenAI-, Gemini-, and Anthropic-shaped JSON payloads
into a single frozen LLMResponse dataclass with normalized ToolCall items,
behind a swappable LLMProviderAdapter Protocol.
100% Python stdlib — zero external packages, zero network calls.
"""

from dataclasses import dataclass, field
import json
from typing import Literal, Protocol

ProviderName = Literal["openai", "gemini", "anthropic", "mock"]


@dataclass(frozen=True)
class ToolCall:
    """Provider-independent representation of a model-requested tool call."""

    call_id: str
    name: str
    arguments: dict[str, object]


@dataclass(frozen=True)
class LLMResponse:
    """Unified response contract consumed by the agent loop."""

    provider: ProviderName
    model: str
    text: str
    tool_calls: tuple[ToolCall, ...] = field(default_factory=tuple)
    input_tokens: int = 0
    output_tokens: int = 0


class LLMProviderAdapter(Protocol):
    """Contract that every provider adapter (mock or live) must satisfy."""

    provider: ProviderName

    def normalize(self, raw_payload: dict[str, object]) -> LLMResponse: ...


def _parse_json_args(raw_args: object) -> dict[str, object]:
    """Parse tool arguments whether a provider sent a dict or a JSON string."""
    if isinstance(raw_args, dict):
        return dict(raw_args)
    if isinstance(raw_args, str):
        parsed = json.loads(raw_args)
        if not isinstance(parsed, dict):
            raise ValueError(f"Tool arguments JSON must decode to a dict, got {type(parsed).__name__}")
        return parsed
    raise ValueError(f"Unsupported tool arguments type: {type(raw_args).__name__}")


class OpenAIAdapter:
    """Normalizes OpenAI-style chat completion envelopes."""

    provider: ProviderName = "openai"

    def normalize(self, raw_payload: dict[str, object]) -> LLMResponse:
        choices = raw_payload["choices"]
        message = choices[0]["message"]
        calls: list[ToolCall] = []
        for item in message.get("tool_calls", []):
            fn = item["function"]
            calls.append(
                ToolCall(
                    call_id=str(item["id"]),
                    name=str(fn["name"]),
                    arguments=_parse_json_args(fn.get("arguments", "{}")),
                )
            )
        usage = raw_payload.get("usage", {})
        return LLMResponse(
            provider=self.provider,
            model=str(raw_payload.get("model", "unknown")),
            text=str(message.get("content") or ""),
            tool_calls=tuple(calls),
            input_tokens=int(usage.get("prompt_tokens", 0)),
            output_tokens=int(usage.get("completion_tokens", 0)),
        )


class GeminiAdapter:
    """Normalizes Gemini-style generateContent envelopes."""

    provider: ProviderName = "gemini"

    def normalize(self, raw_payload: dict[str, object]) -> LLMResponse:
        parts = raw_payload["candidates"][0]["content"]["parts"]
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
                        arguments=_parse_json_args(fc.get("args", {})),
                    )
                )
        usage = raw_payload.get("usageMetadata", {})
        return LLMResponse(
            provider=self.provider,
            model=str(raw_payload.get("modelVersion", "unknown")),
            text="".join(texts),
            tool_calls=tuple(calls),
            input_tokens=int(usage.get("promptTokenCount", 0)),
            output_tokens=int(usage.get("candidatesTokenCount", 0)),
        )


class AnthropicAdapter:
    """Normalizes Anthropic-style messages envelopes."""

    provider: ProviderName = "anthropic"

    def normalize(self, raw_payload: dict[str, object]) -> LLMResponse:
        texts: list[str] = []
        calls: list[ToolCall] = []
        for block in raw_payload.get("content", []):
            block_type = block.get("type")
            if block_type == "text":
                texts.append(str(block.get("text", "")))
            elif block_type == "tool_use":
                calls.append(
                    ToolCall(
                        call_id=str(block["id"]),
                        name=str(block["name"]),
                        arguments=_parse_json_args(block.get("input", {})),
                    )
                )
        usage = raw_payload.get("usage", {})
        return LLMResponse(
            provider=self.provider,
            model=str(raw_payload.get("model", "unknown")),
            text="".join(texts),
            tool_calls=tuple(calls),
            input_tokens=int(usage.get("input_tokens", 0)),
            output_tokens=int(usage.get("output_tokens", 0)),
        )


def handle_agent_turn(adapter: LLMProviderAdapter, raw_payload: dict[str, object]) -> str:
    """Agent logic depends ONLY on LLMResponse — never on provider JSON keys."""
    response = adapter.normalize(raw_payload)
    total = response.input_tokens + response.output_tokens
    if response.tool_calls:
        first = response.tool_calls[0]
        return (
            f"[{response.provider}/{response.model}] call tool "
            f"{first.name}({first.arguments}) | tokens={total}"
        )
    return f"[{response.provider}/{response.model}] reply: {response.text!r} | tokens={total}"


def main() -> None:
    samples: list[tuple[LLMProviderAdapter, dict[str, object]]] = [
        (
            OpenAIAdapter(),
            {
                "model": "gpt-mini",
                "choices": [
                    {
                        "message": {
                            "content": None,
                            "tool_calls": [
                                {
                                    "id": "call_1",
                                    "function": {
                                        "name": "get_status",
                                        "arguments": '{"service": "billing"}',
                                    },
                                }
                            ],
                        }
                    }
                ],
                "usage": {"prompt_tokens": 18, "completion_tokens": 9},
            },
        ),
        (
            GeminiAdapter(),
            {
                "modelVersion": "gemini-flash",
                "candidates": [
                    {
                        "content": {
                            "parts": [
                                {
                                    "functionCall": {
                                        "name": "get_status",
                                        "args": {"service": "billing"},
                                    }
                                }
                            ]
                        }
                    }
                ],
                "usageMetadata": {"promptTokenCount": 16, "candidatesTokenCount": 8},
            },
        ),
        (
            AnthropicAdapter(),
            {
                "model": "claude-haiku",
                "content": [
                    {"type": "text", "text": "Checking billing now."},
                    {
                        "type": "tool_use",
                        "id": "toolu_1",
                        "name": "get_status",
                        "input": {"service": "billing"},
                    },
                ],
                "usage": {"input_tokens": 20, "output_tokens": 11},
            },
        ),
    ]

    print("=== Normalizing 3 Provider Envelopes Through One Agent Function ===")
    for adapter, payload in samples:
        print(handle_agent_turn(adapter, payload))


if __name__ == "__main__":
    main()
