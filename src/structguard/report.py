"""
Validation Report
==================
Rich metadata attached to every generation for logging/monitoring/debugging.
Accessible via `result.report` when using `generate(..., return_report=True)`.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class ValidationReport:
    status: str = "pending"          # "success" | "failed"
    provider: str = ""
    model: str = ""
    retries: int = 0
    repair_applied: bool = False
    validation_time_ms: float = 0.0
    total_time_ms: float = 0.0
    tokens_input: Optional[int] = None
    tokens_output: Optional[int] = None
    errors: list[dict[str, Any]] = field(default_factory=list)

    _start: float = field(default_factory=time.perf_counter, repr=False, compare=False)
    _validation_start: Optional[float] = field(default=None, repr=False, compare=False)

    def mark_validation_start(self) -> None:
        self._validation_start = time.perf_counter()

    def mark_validation_end(self) -> None:
        if self._validation_start is not None:
            self.validation_time_ms = round((time.perf_counter() - self._validation_start) * 1000, 3)

    def finalize(self, status: str) -> "ValidationReport":
        self.status = status
        self.total_time_ms = round((time.perf_counter() - self._start) * 1000, 3)
        return self

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "provider": self.provider,
            "model": self.model,
            "retries": self.retries,
            "repair_applied": self.repair_applied,
            "validation_time_ms": self.validation_time_ms,
            "total_time_ms": self.total_time_ms,
            "tokens_input": self.tokens_input,
            "tokens_output": self.tokens_output,
            "errors": self.errors,
        }

    def __str__(self) -> str:  # pragma: no cover - cosmetic
        icon = "✓" if self.status == "success" else "✗"
        return (
            f"{icon} {self.status.capitalize()} | provider={self.provider} model={self.model} "
            f"retries={self.retries} repair_applied={self.repair_applied} "
            f"validation={self.validation_time_ms}ms total={self.total_time_ms}ms"
        )
