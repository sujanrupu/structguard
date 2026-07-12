from __future__ import annotations

from typing import Any, Optional

from .base import BaseAdapter, RawCompletion


class OllamaAdapter(BaseAdapter):
    provider_name = "Ollama"

    @classmethod
    def matches(cls, client: Any) -> bool:
        return type(client).__module__.startswith("ollama")

    def complete(self, prompt: str, *, model: Optional[str] = None,
                 system: Optional[str] = None, **kwargs) -> RawCompletion:
        model = model or self.default_model or "llama3.1"
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        response = self.client.chat(
            model=model,
            messages=messages,
            format="json",
            **kwargs,
        )
        text = response["message"]["content"] if isinstance(response, dict) else response.message.content
        return RawCompletion(
            text=text,
            model=model,
            provider=self.provider_name,
            raw_response=response,
        )
