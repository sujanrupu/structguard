from __future__ import annotations

from typing import Any

from ..exceptions import UnsupportedProviderError
from .anthropic_adapter import AnthropicAdapter
from .base import BaseAdapter, RawCompletion
from .gemini_adapter import GeminiAdapter
from .groq_adapter import GroqAdapter
from .ollama_adapter import OllamaAdapter
from .openai_adapter import OpenAIAdapter

_REGISTRY: list[type[BaseAdapter]] = [
    OpenAIAdapter,
    AnthropicAdapter,
    GeminiAdapter,
    GroqAdapter,
    OllamaAdapter,
]


def resolve_adapter(client: Any, default_model: str | None = None) -> BaseAdapter:
    """Inspect `client` and return the matching adapter instance."""
    for adapter_cls in _REGISTRY:
        if adapter_cls.matches(client):
            return adapter_cls(client, default_model=default_model)
    raise UnsupportedProviderError(
        "Could not determine LLM provider from the client object. "
        "Pass an OpenAI, Anthropic, Gemini, Groq, or Ollama client instance.",
        context={"client_type": type(client).__name__},
    )


__all__ = ["BaseAdapter", "RawCompletion", "resolve_adapter",
           "OpenAIAdapter", "AnthropicAdapter", "GeminiAdapter", "GroqAdapter", "OllamaAdapter"]
