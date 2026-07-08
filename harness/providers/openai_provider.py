"""OpenAI provider with structured output support."""

import json
import time

import openai

from .base import (
    BaseProvider,
    Message,
    ModelConfig,
    Response,
    ToolDefinition,
    UsageInfo,
)

MAX_RETRIES = 5
BASE_DELAY = 2


class OpenAIProvider(BaseProvider):

    def __init__(self, model_config: ModelConfig):
        kwargs = {}
        if model_config.api_key:
            kwargs["api_key"] = model_config.api_key
        self.client = openai.OpenAI(**kwargs)
        self.model_id = model_config.model_id
        self.temperature = model_config.temperature
        self.max_tokens = model_config.max_tokens

    def format_system_with_cache(self, sections: list[dict]) -> str:
        """OpenAI doesn't have explicit cache control; concatenate sections."""
        return "\n\n".join(s["text"] for s in sections)

    def send(
        self,
        system,
        messages: list[Message],
        tools: list[ToolDefinition] | None = None,
        output_schema: dict | None = None,
    ) -> Response:
        api_messages = self._build_messages(system, messages)

        kwargs = {
            "model": self.model_id,
            "max_completion_tokens": self.max_tokens,
            "temperature": self.temperature,
            "messages": api_messages,
        }

        if tools:
            kwargs["tools"] = [self._format_tool(t) for t in tools]

        if output_schema and not tools:
            kwargs["response_format"] = {"type": "json_object"}

        for attempt in range(MAX_RETRIES):
            try:
                response = self.client.chat.completions.create(**kwargs)
                return self._parse_response(response)
            except openai.RateLimitError:
                if attempt == MAX_RETRIES - 1:
                    raise
                delay = BASE_DELAY * (2 ** attempt)
                print(f"  Rate limited, retrying in {delay}s...")
                time.sleep(delay)
            except openai.APIStatusError as e:
                if e.status_code in (429, 529):
                    if attempt == MAX_RETRIES - 1:
                        raise
                    delay = BASE_DELAY * (2 ** attempt)
                    print(f"  API overloaded, retrying in {delay}s...")
                    time.sleep(delay)
                else:
                    raise

    def _build_messages(
        self, system: str, messages: list[Message]
    ) -> list[dict]:
        """Convert Message objects to OpenAI API format."""
        api_messages = [{"role": "system", "content": system}]
        for msg in messages:
            if msg.tool_results:
                for tr in msg.tool_results:
                    api_messages.append({
                        "role": "tool",
                        "tool_call_id": tr["tool_use_id"],
                        "content": tr["content"],
                    })
            elif msg.tool_calls:
                assistant_msg = {
                    "role": "assistant",
                    "content": msg.content or None,
                    "tool_calls": [
                        {
                            "id": tc["id"],
                            "type": "function",
                            "function": {
                                "name": tc["name"],
                                "arguments": json.dumps(tc["arguments"]),
                            },
                        }
                        for tc in msg.tool_calls
                    ],
                }
                api_messages.append(assistant_msg)
            else:
                api_messages.append({
                    "role": msg.role,
                    "content": msg.content,
                })
        return api_messages

    def _format_tool(self, tool: ToolDefinition) -> dict:
        """Convert ToolDefinition to OpenAI tool format."""
        return {
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.parameters,
            },
        }

    def _parse_response(self, response) -> Response:
        """Parse OpenAI API response into our Response dataclass."""
        choice = response.choices[0]
        message = choice.message

        content_text = message.content or ""
        tool_calls = []

        if message.tool_calls:
            for tc in message.tool_calls:
                tool_calls.append({
                    "id": tc.id,
                    "name": tc.function.name,
                    "arguments": json.loads(tc.function.arguments),
                })

        usage = UsageInfo(
            input_tokens=response.usage.prompt_tokens or 0,
            output_tokens=response.usage.completion_tokens or 0,
            cache_read_tokens=getattr(
                response.usage, "prompt_tokens_details", None
            )
            and getattr(
                response.usage.prompt_tokens_details, "cached_tokens", 0
            )
            or 0,
        )

        return Response(
            content=content_text,
            tool_calls=tool_calls,
            usage=usage,
            stop_reason=choice.finish_reason or "stop",
            raw=response.model_dump(),
        )
