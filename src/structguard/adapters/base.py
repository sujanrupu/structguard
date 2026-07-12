"""
Universal LLM Adapter Layer — base interface.

Every provider adapter implements `.complete(prompt, model=None, **kwargs)`
and returns a `RawCompletion`, giving the rest of the SDK one shape to work
with regardless of provider.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Optional


@dataclass
class RawCompletion:
    text: str
    model: str
    provider: str
    tokens_input: Optional[int] = None
    tokens_output: Optional[int] = None
    raw_response: Any = None


class BaseAdapter(ABC):
    provider_name: str = "base"

    def __init__(self, client: Any, default_model: Optional[str] = None):
        self.client = client
        self.default_model = default_model

    @abstractmethod
    def complete(self, prompt: str, *, model: Optional[str] = None,
                 system: Optional[str] = None, **kwargs) -> RawCompletion:
        """Send `prompt` to the provider and return a RawCompletion."""
        raise NotImplementedError

    @classmethod
    @abstractmethod
    def matches(cls, client: Any) -> bool:
        """Return True if `client` is an instance this adapter knows how to drive."""
        raise NotImplementedError
