import pytest

from structguard.repair import repair_json
from structguard.exceptions import JsonRepairError


def test_valid_json_passes_through_no_repair():
    data, repaired = repair_json('{"a": 1, "b": "two"}')
    assert data == {"a": 1, "b": "two"}
    assert repaired is False


def test_strips_markdown_code_fences():
    raw = '```json\n{"a": 1}\n```'
    data, repaired = repair_json(raw)
    assert data == {"a": 1}
    assert repaired is True


def test_fixes_trailing_comma():
    raw = '{"a": 1, "b": 2,}'
    data, repaired = repair_json(raw)
    assert data == {"a": 1, "b": 2}
    assert repaired is True


def test_extracts_json_from_surrounding_prose():
    raw = 'Sure! Here is the JSON:\n{"a": 1}\nLet me know if you need anything else.'
    data, repaired = repair_json(raw)
    assert data == {"a": 1}


def test_fixes_unclosed_braces():
    raw = '{"a": 1, "b": {"c": 2}'
    data, repaired = repair_json(raw)
    assert data == {"a": 1, "b": {"c": 2}}
    assert repaired is True


def test_empty_response_raises():
    with pytest.raises(JsonRepairError):
        repair_json("")


def test_unrepairable_garbage_raises():
    with pytest.raises(JsonRepairError):
        repair_json("this is not json at all @#$%^&*(")
