"""
Structured exception hierarchy for StructGuard.

Every exception carries actionable debugging context instead of a bare message,
so application code can log/handle failures precisely.
"""
from __future__ import annotations

from typing import Any, Optional


class StructGuardError(Exception):
    """Base class for all StructGuard exceptions."""

    def __init__(self, message: str, *, context: Optional[dict[str, Any]] = None):
        self.message = message
        self.context = context or {}
        super().__init__(self._format())

    def _format(self) -> str:
        if not self.context:
            return self.message
        ctx = ", ".join(f"{k}={v!r}" for k, v in self.context.items())
        return f"{self.message} ({ctx})"


class UnsupportedProviderError(StructGuardError):
    """Raised when an LLM client cannot be mapped to a known adapter."""


class SchemaValidationError(StructGuardError):
    """Raised when the final (possibly repaired) output fails schema validation."""

    def __init__(self, message: str, *, errors: Optional[list[dict[str, Any]]] = None, raw_output: str = ""):
        self.errors = errors or []
        self.raw_output = raw_output
        super().__init__(message, context={"error_count": len(self.errors)})


class JsonRepairError(StructGuardError):
    """Raised when the repair engine cannot turn raw text into valid JSON."""

    def __init__(self, message: str, *, raw_output: str = ""):
        self.raw_output = raw_output
        super().__init__(message, context={"raw_output_preview": raw_output[:120]})


class RetryLimitExceeded(StructGuardError):
    """Raised when max_retries is exhausted without producing a valid object."""

    def __init__(self, message: str, *, attempts: int, last_error: Optional[Exception] = None):
        self.attempts = attempts
        self.last_error = last_error
        super().__init__(message, context={"attempts": attempts, "last_error": str(last_error) if last_error else None})


class InvalidResponseError(StructGuardError):
    """Raised when the LLM provider returns an empty or malformed raw response."""


class InvalidSchemaError(StructGuardError):
    """Raised when the schema passed to `generate()` is not a supported type."""
