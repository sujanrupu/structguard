import pytest
from pydantic import BaseModel

import structguard.core as core_module
from structguard import generate, RetryLimitExceeded
from structguard.adapters.base import BaseAdapter, RawCompletion


class Incident(BaseModel):
    summary: str
    priority: str


class FakeAdapter(BaseAdapter):
    """Test double: returns a scripted sequence of raw completions."""
    provider_name = "Fake"

    def __init__(self, responses):
        super().__init__(client=None, default_model="fake-model")
        self._responses = iter(responses)
        self.calls = 0

    @classmethod
    def matches(cls, client):
        return True

    def complete(self, prompt, *, model=None, system=None, **kwargs):
        self.calls += 1
        text = next(self._responses)
        return RawCompletion(text=text, model="fake-model", provider=self.provider_name,
                              tokens_input=10, tokens_output=5)


def test_generate_success_first_try(monkeypatch):
    adapter = FakeAdapter(['{"summary": "ok", "priority": "P2"}'])
    monkeypatch.setattr(core_module, "resolve_adapter", lambda llm, default_model=None: adapter)

    result = generate(llm=object(), prompt="Summarize", schema=Incident)
    assert isinstance(result, Incident)
    assert result.summary == "ok"
    assert adapter.calls == 1


def test_generate_repairs_malformed_json(monkeypatch):
    adapter = FakeAdapter(['```json\n{"summary": "ok", "priority": "P1",}\n```'])
    monkeypatch.setattr(core_module, "resolve_adapter", lambda llm, default_model=None: adapter)

    result = generate(llm=object(), prompt="Summarize", schema=Incident, return_report=True)
    assert result.data.priority == "P1"
    assert result.report.repair_applied is True
    assert result.report.status == "success"


def test_generate_retries_on_validation_failure_then_succeeds(monkeypatch):
    adapter = FakeAdapter([
        '{"summary": "ok"}',                          # missing "priority" -> fails validation
        '{"summary": "ok", "priority": "P3"}',         # fixed on retry
    ])
    monkeypatch.setattr(core_module, "resolve_adapter", lambda llm, default_model=None: adapter)

    result = generate(llm=object(), prompt="Summarize", schema=Incident, max_retries=2, return_report=True)
    assert result.data.priority == "P3"
    assert result.report.retries == 1
    assert adapter.calls == 2


def test_generate_raises_retry_limit_exceeded_when_always_invalid(monkeypatch):
    adapter = FakeAdapter(['{"summary": "ok"}'] * 3)
    monkeypatch.setattr(core_module, "resolve_adapter", lambda llm, default_model=None: adapter)

    with pytest.raises(RetryLimitExceeded) as exc_info:
        generate(llm=object(), prompt="Summarize", schema=Incident, max_retries=2)
    assert exc_info.value.attempts == 3
    assert adapter.calls == 3
