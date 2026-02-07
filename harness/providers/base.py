"""Abstract provider interface for LLM API calls."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ModelConfig:
    name: str
    provider: str
    model_id: str
    temperature: float = 0.0
    max_tokens: int = 4096


@dataclass
class Message:
    role: str  # "user" or "assistant"
    content: str
    tool_calls: list[dict] = field(default_factory=list)
    tool_results: list[dict] = field(default_factory=list)


@dataclass
class ToolDefinition:
    name: str
    description: str
    parameters: dict  # JSON Schema


@dataclass
class UsageInfo:
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0
    cache_creation_tokens: int = 0


@dataclass
class Response:
    content: str
    tool_calls: list[dict] = field(default_factory=list)
    usage: UsageInfo = field(default_factory=UsageInfo)
    stop_reason: str = "end_turn"
    raw: Any = None


class BaseProvider(ABC):
    """Abstract base for LLM providers."""

    model_id: str

    @abstractmethod
    def send(
        self,
        system: Any,
        messages: list[Message],
        tools: list[ToolDefinition] | None = None,
        output_schema: dict | None = None,
    ) -> Response:
        """Send a conversation turn and return the response.

        Args:
            system: System prompt in provider-native format.
            messages: Full conversation history.
            tools: Optional tool definitions for function calling.
            output_schema: Optional JSON schema for structured output.
        """
        ...

    @abstractmethod
    def format_system_with_cache(
        self, sections: list[dict]
    ) -> Any:
        """Format system prompt sections with provider-specific caching.

        Each section is {"text": str, "cache": bool}.
        Returns provider-native system format.
        """
        ...
