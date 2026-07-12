from __future__ import annotations

from typing import Any, Optional

from .base import BaseAdapter, RawCompletion


class GeminiAdapter(BaseAdapter):
    provider_name = "Gemini"

    @classmethod
    def matches(cls, client: Any) -> bool:
        return type(client).__module__.startswith("google.generativeai")

    def complete(self, prompt: str, *, model: Optional[str] = None,
                 system: Optional[str] = None, **kwargs) -> RawCompletion:
        model_name = model or self.default_model or "gemini-1.5-pro"
        full_prompt = f"{system}\n\n{prompt}" if system else prompt

        # google-generativeai's GenerativeModel is created per-model, so if the
        # caller passed the module/client directly we instantiate here.
        model_obj = self.client if hasattr(self.client, "generate_content") else self.client.GenerativeModel(model_name)
        response = model_obj.generate_content(
            full_prompt,
            generation_config={"response_mime_type": "application/json"},
            **kwargs,
        )
        usage = getattr(response, "usage_metadata", None)
        return RawCompletion(
            text=response.text,
            model=model_name,
            provider=self.provider_name,
            tokens_input=getattr(usage, "prompt_token_count", None) if usage else None,
            tokens_output=getattr(usage, "candidates_token_count", None) if usage else None,
            raw_response=response,
        )
