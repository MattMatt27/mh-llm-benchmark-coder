from .base import BaseProvider, ModelConfig


def create_provider(model_config: ModelConfig) -> BaseProvider:
    """Create a provider instance based on config."""
    if model_config.provider == "anthropic":
        from .anthropic_provider import AnthropicProvider
        return AnthropicProvider(model_config)
    elif model_config.provider == "google":
        from .google_provider import GoogleProvider
        return GoogleProvider(model_config)
    elif model_config.provider == "openai":
        from .openai_provider import OpenAIProvider
        return OpenAIProvider(model_config)
    else:
        raise ValueError(f"Unknown provider: {model_config.provider}")
