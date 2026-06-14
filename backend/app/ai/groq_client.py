"""Thin async wrapper around the Groq chat-completions API (OpenAI-compatible).

TDD §6.2: retries on HTTP 429 with exponential backoff (1s, 2s, 4s), 30s
request timeout, and a controlled multi-turn tool-calling loop.
"""

import asyncio
import json
import logging
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from typing import Any

import httpx

from app.config import settings

logger = logging.getLogger(__name__)

CHAT_COMPLETIONS_PATH = "/chat/completions"
REQUEST_TIMEOUT_SECONDS = 30.0
RETRY_BACKOFF_SECONDS: tuple[float, ...] = (1.0, 2.0, 4.0)
MAX_TOOL_ITERATIONS = 3

ToolExecutor = Callable[[str, dict[str, Any]], Awaitable[Any]]


@dataclass
class GroqToolCall:
    id: str
    name: str
    arguments: str


@dataclass
class GroqResponse:
    content: str | None
    tool_calls: list[GroqToolCall] = field(default_factory=list)
    finish_reason: str | None = None


class GroqClient:
    """Async client for `POST /chat/completions` on the Groq API."""

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        base_url: str | None = None,
    ) -> None:
        self.api_key = api_key if api_key is not None else settings.groq_api_key
        self.model = model or settings.groq_model
        self.base_url = (base_url or settings.groq_base_url).rstrip("/")

    async def chat(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        temperature: float = 0.7,
        max_tokens: int = 1000,
        response_format: dict[str, str] | None = None,
    ) -> GroqResponse:
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = "auto"
        if response_format:
            payload["response_format"] = response_format

        data = await self._post_with_retry(payload)
        choice = data["choices"][0]
        message = choice["message"]

        tool_calls = [
            GroqToolCall(
                id=tool_call["id"],
                name=tool_call["function"]["name"],
                arguments=tool_call["function"]["arguments"],
            )
            for tool_call in message.get("tool_calls") or []
        ]
        return GroqResponse(
            content=message.get("content"),
            tool_calls=tool_calls,
            finish_reason=choice.get("finish_reason"),
        )

    async def chat_with_tools(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
        tool_executor: ToolExecutor,
        *,
        max_iterations: int = MAX_TOOL_ITERATIONS,
        temperature: float = 0.7,
        max_tokens: int = 1000,
    ) -> str:
        """TDD §6.3: run the controlled tool-calling loop and return the final
        assistant text. `tool_executor(name, arguments)` is called for each
        tool call and its return value is JSON-serialized back to the model."""
        conversation = list(messages)

        for _ in range(max_iterations):
            response = await self.chat(conversation, tools=tools, temperature=temperature, max_tokens=max_tokens)

            if not response.tool_calls:
                return response.content or ""

            conversation.append(_assistant_message(response))

            for tool_call in response.tool_calls:
                arguments = json.loads(tool_call.arguments or "{}")
                result = await tool_executor(tool_call.name, arguments)
                conversation.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(result, default=str),
                    }
                )

        final_response = await self.chat(conversation, temperature=temperature, max_tokens=max_tokens)
        return final_response.content or ""

    async def _post_with_retry(self, payload: dict[str, Any]) -> dict[str, Any]:
        url = f"{self.base_url}{CHAT_COMPLETIONS_PATH}"
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}

        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT_SECONDS) as client:
            for attempt, delay in enumerate((0.0, *RETRY_BACKOFF_SECONDS)):
                if delay:
                    await asyncio.sleep(delay)

                response = await client.post(url, headers=headers, json=payload)
                if response.status_code == 429 and attempt < len(RETRY_BACKOFF_SECONDS):
                    logger.warning("Groq API rate limited (attempt %d), retrying in %.0fs", attempt + 1, delay)
                    continue

                response.raise_for_status()
                return response.json()

        raise RuntimeError("unreachable")  # pragma: no cover


def _assistant_message(response: GroqResponse) -> dict[str, Any]:
    return {
        "role": "assistant",
        "content": response.content,
        "tool_calls": [
            {
                "id": tool_call.id,
                "type": "function",
                "function": {"name": tool_call.name, "arguments": tool_call.arguments},
            }
            for tool_call in response.tool_calls
        ],
    }
