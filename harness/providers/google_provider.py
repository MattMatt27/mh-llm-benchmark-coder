"""Google Gemini provider with context caching and structured output."""

import json
import time

from google import genai
from google.genai import types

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


class GoogleProvider(BaseProvider):

    def __init__(self, model_config: ModelConfig):
        kwargs = {}
        if model_config.api_key:
            kwargs["api_key"] = model_config.api_key
        self.client = genai.Client(**kwargs)
        self.model_id = model_config.model_id
        self.temperature = model_config.temperature
        self.max_tokens = model_config.max_tokens
        self._cached_content_name = None

    def format_system_with_cache(self, sections: list[dict]) -> str:
        """Gemini caching is handled at the request level, so just concatenate."""
        return "\n\n".join(s["text"] for s in sections)

    def create_cache(self, system_text: str):
        """Create a Gemini context cache for the system prompt.

        Called once per paper before the multi-turn coding conversation.
        The 1-hour TTL is sufficient for coding one paper.
        """
        try:
            cache = self.client.caches.create(
                model=self.model_id,
                config=types.CreateCachedContentConfig(
                    system_instruction=system_text,
                    ttl="3600s",
                ),
            )
            self._cached_content_name = cache.name
        except Exception as e:
            print(f"  Warning: Could not create Gemini cache: {e}")
            print("  Proceeding without caching.")
            self._cached_content_name = None

    def delete_cache(self):
        """Clean up cache after a paper is complete."""
        if self._cached_content_name:
            try:
                self.client.caches.delete(name=self._cached_content_name)
            except Exception:
                pass
            self._cached_content_name = None

    def send(
        self,
        system,
        messages: list[Message],
        tools: list[ToolDefinition] | None = None,
        output_schema: dict | None = None,
    ) -> Response:
        contents = self._build_contents(messages)

        config_kwargs = {
            "temperature": self.temperature,
            "max_output_tokens": self.max_tokens,
        }

        if self._cached_content_name:
            config_kwargs["cached_content"] = self._cached_content_name
            system_instruction = None
        else:
            system_instruction = system

        if output_schema and not tools:
            config_kwargs["response_mime_type"] = "application/json"

        if tools:
            config_kwargs["tools"] = [
                types.Tool(
                    function_declarations=[
                        self._format_tool(t) for t in tools
                    ]
                )
            ]

        config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            **config_kwargs,
        )

        for attempt in range(MAX_RETRIES):
            try:
                response = self.client.models.generate_content(
                    model=self.model_id,
                    contents=contents,
                    config=config,
                )
                return self._parse_response(response)
            except Exception as e:
                error_str = str(e).lower()
                if "rate" in error_str or "quota" in error_str or "429" in error_str:
                    if attempt == MAX_RETRIES - 1:
                        raise
                    delay = BASE_DELAY * (2 ** attempt)
                    print(f"  Rate limited, retrying in {delay}s...")
                    time.sleep(delay)
                else:
                    raise

    def _build_contents(self, messages: list[Message]) -> list:
        """Convert Message objects to Gemini contents format."""
        contents = []
        for msg in messages:
            if msg.tool_results:
                parts = []
                for tr in msg.tool_results:
                    parts.append(types.Part.from_function_response(
                        name=tr.get("name", "tool"),
                        response={"result": tr["content"]},
                    ))
                contents.append(types.Content(role="user", parts=parts))
            elif msg.tool_calls:
                parts = []
                if msg.content:
                    parts.append(types.Part.from_text(text=msg.content))
                for tc in msg.tool_calls:
                    parts.append(types.Part.from_function_call(
                        name=tc["name"],
                        args=tc["arguments"],
                    ))
                contents.append(types.Content(role="model", parts=parts))
            else:
                role = "model" if msg.role == "assistant" else "user"
                contents.append(types.Content(
                    role=role,
                    parts=[types.Part.from_text(text=msg.content)],
                ))
        return contents

    def _format_tool(self, tool: ToolDefinition):
        """Convert ToolDefinition to Gemini function declaration."""
        return types.FunctionDeclaration(
            name=tool.name,
            description=tool.description,
            parameters=tool.parameters,
        )

    def _parse_response(self, response) -> Response:
        """Parse Gemini API response into our Response dataclass."""
        content_text = ""
        tool_calls = []

        if response.candidates:
            candidate = response.candidates[0]
            for part in candidate.content.parts:
                if hasattr(part, "text") and part.text:
                    content_text += part.text
                if hasattr(part, "function_call") and part.function_call:
                    fc = part.function_call
                    tool_calls.append({
                        "id": fc.name,  # Gemini doesn't use separate IDs
                        "name": fc.name,
                        "arguments": dict(fc.args) if fc.args else {},
                    })

        # Parse usage
        usage_meta = response.usage_metadata if hasattr(response, "usage_metadata") else None
        usage = UsageInfo(
            input_tokens=getattr(usage_meta, "prompt_token_count", 0) or 0,
            output_tokens=getattr(usage_meta, "candidates_token_count", 0) or 0,
            cache_read_tokens=getattr(usage_meta, "cached_content_token_count", 0) or 0,
        )

        stop_reason = "end_turn"
        if response.candidates:
            finish = response.candidates[0].finish_reason
            if finish:
                stop_reason = str(finish)

        return Response(
            content=content_text,
            tool_calls=tool_calls,
            usage=usage,
            stop_reason=stop_reason,
            raw=str(response),
        )
