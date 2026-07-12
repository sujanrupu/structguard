import dataclasses

import pytest
from pydantic import BaseModel, ValidationError

from structguard.schema.engine import normalize
from structguard.exceptions import InvalidSchemaError


class Incident(BaseModel):
    summary: str
    priority: str
    confidence: float


@dataclasses.dataclass
class IncidentDC:
    summary: str
    priority: str


def test_pydantic_schema_detected_and_validates():
    ns = normalize(Incident)
    assert ns.kind == "pydantic"
    obj = ns.validate({"summary": "DB down", "priority": "P1", "confidence": 0.9})
    assert isinstance(obj, Incident)
    assert obj.priority == "P1"


def test_pydantic_schema_rejects_bad_data():
    ns = normalize(Incident)
    with pytest.raises(ValidationError):
        ns.validate({"summary": "DB down", "priority": "P1"})  # missing confidence


def test_dataclass_schema_detected_and_validates():
    ns = normalize(IncidentDC)
    assert ns.kind == "dataclass"
    obj = ns.validate({"summary": "x", "priority": "P2"})
    assert obj.summary == "x"


def test_json_schema_dict_detected_and_validates():
    schema = {
        "type": "object",
        "properties": {"summary": {"type": "string"}},
        "required": ["summary"],
    }
    ns = normalize(schema)
    assert ns.kind == "json_schema"
    result = ns.validate({"summary": "ok"})
    assert result == {"summary": "ok"}


def test_json_schema_missing_required_field_raises():
    schema = {"type": "object", "properties": {"summary": {"type": "string"}}, "required": ["summary"]}
    ns = normalize(schema)
    with pytest.raises(ValidationError):
        ns.validate({})


def test_unsupported_schema_raises_invalid_schema_error():
    with pytest.raises(InvalidSchemaError):
        normalize(42)


def test_json_schema_output_generated_for_pydantic():
    ns = normalize(Incident)
    js = ns.json_schema()
    assert "properties" in js
    assert "summary" in js["properties"]
