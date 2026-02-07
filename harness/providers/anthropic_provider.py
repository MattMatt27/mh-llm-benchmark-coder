"""Anthropic Claude provider with prompt caching and structured output."""

import json
import time

import anthropic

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


class AnthropicProvider(BaseProvider):

    def __init__(self, model_config: ModelConfig):
        kwargs = {}
        if model_config.api_key:
            kwargs["api_key"] = model_config.api_key
        self.client = anthropic.Anthropic(**kwargs)
        self.model_id = model_config.model_id
        self.temperature = model_config.temperature
        self.max_tokens = model_config.max_tokens

    def format_system_with_cache(self, sections: list[dict]) -> list[dict]:
        """Return list of text blocks with cache_control on cached sections."""
        result = []
        for section in sections:
            block = {"type": "text", "text": section["text"]}
            if section.get("cache"):
                block["cache_control"] = {"type": "ephemeral"}
            result.append(block)
        return result

    def send(
        self,
        system,
        messages: list[Message],
        tools: list[ToolDefinition] | None = None,
        output_schema: dict | None = None,
    ) -> Response:
        api_messages = self._build_messages(messages)

        kwargs = {
            "model": self.model_id,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "system": system,
            "messages": api_messages,
        }

        if tools:
            kwargs["tools"] = [self._format_tool(t) for t in tools]

        # Use structured output when schema provided and no tools active
        # (tool_use and structured output can conflict)
        if output_schema and not tools:
            kwargs["headers"] = {"anthropic-beta": "output-128k-2025-02-19"}

        for attempt in range(MAX_RETRIES):
            try:
                response = self.client.messages.create(**kwargs)
                return self._parse_response(response)
            except anthropic.RateLimitError:
                if attempt == MAX_RETRIES - 1:
                    raise
                delay = BASE_DELAY * (2 ** attempt)
                print(f"  Rate limited, retrying in {delay}s...")
                time.sleep(delay)
            except anthropic.APIStatusError as e:
                if e.status_code == 529:  # Overloaded
                    if attempt == MAX_RETRIES - 1:
                        raise
                    delay = BASE_DELAY * (2 ** attempt)
                    print(f"  API overloaded, retrying in {delay}s...")
                    time.sleep(delay)
                else:
                    raise

    def _build_messages(self, messages: list[Message]) -> list[dict]:
        """Convert Message objects to Anthropic API format."""
        api_messages = []
        for msg in messages:
            if msg.tool_results:
                # Tool result message
                content = []
                for tr in msg.tool_results:
                    content.append({
                        "type": "tool_result",
                        "tool_use_id": tr["tool_use_id"],
                        "content": tr["content"],
                    })
                if msg.content:
                    content.insert(0, {"type": "text", "text": msg.content})
                api_messages.append({"role": "user", "content": content})
            elif msg.tool_calls:
                # Assistant message with tool calls
                content = []
                if msg.content:
                    content.append({"type": "text", "text": msg.content})
                for tc in msg.tool_calls:
                    content.append({
                        "type": "tool_use",
                        "id": tc["id"],
                        "name": tc["name"],
                        "input": tc["arguments"],
                    })
                api_messages.append({"role": "assistant", "content": content})
            else:
                api_messages.append({
                    "role": msg.role,
                    "content": msg.content,
                })
        return api_messages

    def _format_tool(self, tool: ToolDefinition) -> dict:
        """Convert ToolDefinition to Anthropic tool format."""
        return {
            "name": tool.name,
            "description": tool.description,
            "input_schema": tool.parameters,
        }

    def _parse_response(self, response) -> Response:
        """Parse Anthropic API response into our Response dataclass."""
        content_text = ""
        tool_calls = []

        for block in response.content:
            if block.type == "text":
                content_text += block.text
            elif block.type == "tool_use":
                tool_calls.append({
                    "id": block.id,
                    "name": block.name,
                    "arguments": block.input,
                })

        usage = UsageInfo(
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens,
            cache_read_tokens=getattr(
                response.usage, "cache_read_input_tokens", 0
            ) or 0,
            cache_creation_tokens=getattr(
                response.usage, "cache_creation_input_tokens", 0
            ) or 0,
        )

        return Response(
            content=content_text,
            tool_calls=tool_calls,
            usage=usage,
            stop_reason=response.stop_reason,
            raw=json.loads(response.model_dump_json()),
        )
