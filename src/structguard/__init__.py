"""
StructGuard — Reliable structured outputs for production LLM applications.

    from structguard import generate

    incident = generate(llm=client, prompt="Summarize this incident.", schema=Incident)
"""
from .core import GenerationResult, generate
from .exceptions import (
    InvalidResponseError,
    InvalidSchemaError,
    JsonRepairError,
    RetryLimitExceeded,
    SchemaValidationError,
    StructGuardError,
    UnsupportedProviderError,
)
from .report import ValidationReport

__version__ = "0.1.0"

__all__ = [
    "generate",
    "GenerationResult",
    "ValidationReport",
    "StructGuardError",
    "SchemaValidationError",
    "JsonRepairError",
    "RetryLimitExceeded",
    "UnsupportedProviderError",
    "InvalidResponseError",
    "InvalidSchemaError",
    "__version__",
]
