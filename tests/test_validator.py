import pytest
from pydantic import BaseModel

from structguard.schema.engine import normalize
from structguard.validator import validate, errors_to_feedback_prompt
from structguard.exceptions import SchemaValidationError


class Incident(BaseModel):
    summary: str
    priority: str
    confidence: float


def test_validate_success_returns_instance():
    ns = normalize(Incident)
    obj = validate(ns, {"summary": "x", "priority": "P1", "confidence": 0.5})
    assert obj.confidence == 0.5


def test_validate_failure_raises_structguard_error_with_details():
    ns = normalize(Incident)
    with pytest.raises(SchemaValidationError) as exc_info:
        validate(ns, {"summary": "x"})
    err = exc_info.value
    assert len(err.errors) >= 1
    fields = {e["field"] for e in err.errors}
    assert "priority" in fields
    assert "confidence" in fields


def test_feedback_prompt_lists_all_errors():
    errors = [
        {"field": "priority", "issue": "field required", "type": "missing"},
        {"field": "confidence", "issue": "field required", "type": "missing"},
    ]
    prompt = errors_to_feedback_prompt(errors)
    assert "priority" in prompt
    assert "confidence" in prompt
    assert "JSON" in prompt
