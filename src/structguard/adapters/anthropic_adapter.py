from __future__ import annotations

from typing import Any, Optional

from .base import BaseAdapter, RawCompletion


class AnthropicAdapter(BaseAdapter):
    provider_name = "Anthropic"

    @classmethod
    def matches(cls, client: Any) -> bool:
        return type(client).__module__.startswith("anthropic")

    def complete(self, prompt: str, *, model: Optional[str] = None,
                 system: Optional[str] = None, **kwargs) -> RawCompletion:
        model = model or self.default_model or "claude-sonnet-4-6"
        response = self.client.messages.create(
            model=model,
            max_tokens=kwargs.pop("max_tokens", 1024),
            system=system or "You respond with valid JSON only, matching the requested schema.",
            messages=[{"role": "user", "content": prompt}],
            **kwargs,
        )
        text = "".join(block.text for block in response.content if getattr(block, "type", None) == "text")
        usage = getattr(response, "usage", None)
        return RawCompletion(
            text=text,
            model=model,
            provider=self.provider_name,
            tokens_input=getattr(usage, "input_tokens", None) if usage else None,
            tokens_output=getattr(usage, "output_tokens", None) if usage else None,
            raw_response=response,
        )
