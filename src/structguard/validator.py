"""
Intelligent Output Validator
==============================
Runs the parsed/repaired JSON object through the schema engine and turns
pydantic's ValidationError into a compact, LLM-readable error list that the
retry engine can feed back as corrective feedback.
"""
from __future__ import annotations

from typing import Any

from pydantic import ValidationError

from .exceptions import SchemaValidationError
from .schema.engine import NormalizedSchema


def validate(schema: NormalizedSchema, data: dict, raw_output: str = "") -> Any:
    """
    Validate `data` against `schema`.
    Returns the validated instance (or dict for json_schema kind).
    Raises SchemaValidationError with a structured `.errors` list on failure.
    """
    try:
        return schema.validate(data)
    except ValidationError as exc:
        raise SchemaValidationError(
            f"Output failed schema validation with {exc.error_count()} error(s).",
            errors=format_errors(exc),
            raw_output=raw_output,
        ) from exc


def format_errors(exc: ValidationError) -> list[dict[str, Any]]:
    """Convert pydantic errors into a compact, serializable list."""
    formatted = []
    for err in exc.errors():
        formatted.append(
            {
                "field": ".".join(str(p) for p in err["loc"]) or "<root>",
                "issue": err["msg"],
                "type": err["type"],
            }
        )
    return formatted


def errors_to_feedback_prompt(errors: list[dict[str, Any]]) -> str:
    """
    Render validation errors as the corrective feedback message sent back
    to the LLM on retry (see spec section "Intelligent Retry Engine").
    """
    lines = ["Your previous response failed schema validation.", "", "Errors:"]
    for e in errors:
        lines.append(f"- {e['field']}: {e['issue']}")
    lines.append("")
    lines.append("Please regenerate a complete, valid JSON object that fixes every error above. "
                  "Return ONLY the JSON object, with no commentary or markdown formatting.")
    return "\n".join(lines)
