from __future__ import annotations

from typing import Any, Optional

from .base import BaseAdapter, RawCompletion


class GroqAdapter(BaseAdapter):
    provider_name = "Groq"

    @classmethod
    def matches(cls, client: Any) -> bool:
        return type(client).__module__.startswith("groq")

    def complete(self, prompt: str, *, model: Optional[str] = None,
                 system: Optional[str] = None, **kwargs) -> RawCompletion:
        model = model or self.default_model or "llama-3.3-70b-versatile"
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        response = self.client.chat.completions.create(
            model=model,
            messages=messages,
            response_format={"type": "json_object"},
            **kwargs,
        )
        choice = response.choices[0].message.content
        usage = getattr(response, "usage", None)
        return RawCompletion(
            text=choice or "",
            model=model,
            provider=self.provider_name,
            tokens_input=getattr(usage, "prompt_tokens", None) if usage else None,
            tokens_output=getattr(usage, "completion_tokens", None) if usage else None,
            raw_response=response,
        )
