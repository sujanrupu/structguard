"""
Core orchestrator: the `generate()` function.

This wires together every module in the pipeline:
  1. Normalize the schema (schema/engine.py)
  2. Augment the prompt with schema instructions (prompting below)
  3. Call the LLM through the resolved adapter (adapters/)
  4. Parse + repair the raw text into JSON (repair.py)
  5. Validate against the schema (validator.py)
  6. On failure: build corrective feedback and retry (retry.py), up to max_retries
  7. Return the validated object (+ optional ValidationReport)
"""
from __future__ import annotations

import json
from typing import Any, Optional, Union

from .adapters import resolve_adapter
from .exceptions import InvalidResponseError, RetryLimitExceeded, SchemaValidationError
from .logging_utils import (
    configure_debug_logging,
    log_raw_output,
    log_repair,
    log_retry,
    log_success,
    log_validation_error,
)
from .repair import repair_json
from .report import ValidationReport
from .retry import build_retry_prompt
from .schema.engine import normalize
from .validator import validate


class GenerationResult:
    """Wrapper returned when return_report=True: the object plus its report."""

    def __init__(self, data: Any, report: ValidationReport):
        self.data = data
        self.report = report

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        return f"GenerationResult(data={self.data!r}, report={self.report})"


def _build_schema_prompt(user_prompt: str, json_schema: dict) -> str:
    """Provider-Independent Prompting: append schema guidance to the developer's prompt."""
    schema_str = json.dumps(json_schema, indent=2)
    return (
        f"{user_prompt}\n\n"
        "---\n"
        "Respond with ONLY a single valid JSON object (no markdown fences, no commentary) "
        "that strictly conforms to this JSON Schema:\n"
        f"{schema_str}"
    )


def generate(
    *,
    llm: Any,
    prompt: str,
    schema: Any,
    model: Optional[str] = None,
    system: Optional[str] = None,
    max_retries: int = 2,
    debug: bool = False,
    return_report: bool = False,
    **provider_kwargs: Any,
) -> Union[Any, GenerationResult]:
    """
    Generate a schema-validated object from an LLM.

    Args:
        llm: an initialized OpenAI / Anthropic / Gemini / Groq / Ollama client.
        prompt: the developer's natural-language instruction.
        schema: a Pydantic BaseModel, dataclass, TypedDict, or JSON Schema dict.
        model: override the provider's default model.
        system: optional system prompt.
        max_retries: number of corrective retries after the first attempt (default 2).
        debug: emit full lifecycle logs via the "structguard" logger.
        return_report: if True, return a GenerationResult(data, report) instead of just data.
        **provider_kwargs: forwarded verbatim to the underlying provider call.

    Returns:
        A validated instance of `schema` (or dict, for JSON Schema), or a
        GenerationResult wrapping it + a ValidationReport.

    Raises:
        UnsupportedProviderError, InvalidSchemaError, JsonRepairError,
        SchemaValidationError, RetryLimitExceeded, InvalidResponseError
    """
    configure_debug_logging(debug)

    normalized_schema = normalize(schema)
    adapter = resolve_adapter(llm, default_model=model)
    report = ValidationReport(provider=adapter.provider_name, model=model or adapter.default_model or "")

    current_prompt = _build_schema_prompt(prompt, normalized_schema.json_schema())
    last_errors: list[dict] = []
    last_exc: Optional[Exception] = None

    attempts = max_retries + 1
    for attempt in range(1, attempts + 1):
        if attempt > 1:
            log_retry(attempt - 1, max_retries)
            report.retries += 1
            current_prompt = build_retry_prompt(
                _build_schema_prompt(prompt, normalized_schema.json_schema()), last_errors
            )

        completion = adapter.complete(current_prompt, model=model, system=system, **provider_kwargs)
        log_raw_output(completion.text)

        if not completion.text or not completion.text.strip():
            last_exc = InvalidResponseError(
                "LLM returned an empty response.", context={"provider": adapter.provider_name}
            )
            continue

        try:
            parsed, repaired = repair_json(completion.text)
            log_repair(repaired, json.dumps(parsed) if repaired else None)
            report.repair_applied = report.repair_applied or repaired
        except Exception as exc:  # JsonRepairError
            last_exc = exc
            last_errors = [{"field": "<root>", "issue": str(exc), "type": "json_repair_error"}]
            continue

        report.mark_validation_start()
        try:
            validated = validate(normalized_schema, parsed, raw_output=completion.text)
        except SchemaValidationError as exc:
            report.mark_validation_end()
            log_validation_error(exc.errors)
            last_exc = exc
            last_errors = exc.errors
            continue
        report.mark_validation_end()

        report.tokens_input = completion.tokens_input
        report.tokens_output = completion.tokens_output
        report.finalize("success")
        log_success(validated)

        return GenerationResult(validated, report) if return_report else validated

    report.errors = last_errors
    report.finalize("failed")
    raise RetryLimitExceeded(
        f"Failed to produce a schema-valid response after {attempts} attempt(s).",
        attempts=attempts,
        last_error=last_exc,
    )
