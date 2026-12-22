import asyncio
import json
import pytest
from pydantic import ValidationError

from app.config import settings
from app.models.schemas import WorkloadExtraction, WorkloadLine
from app.services import llm_intake_service
from app.services.llm_intake_service import parse_plain_english_workload, validate_llm_json


def test_validate_llm_json_accepts_valid_payload():
    payload = json.dumps(
        [
            {
                "name": "Ticket Tagger",
                "provider": "openai",
                "model": "gpt-4o",
                "requests_per_month": 200000,
                "avg_input_tokens": 500,
                "avg_output_tokens": 50,
                "task_type": "classification_extraction",
                "quality_requirement": "good_enough",
                "repeated_prefix_share": 0.4,
                "batch_eligible_share": 1.0,
                "inferred_fields": ["avg_input_tokens", "avg_output_tokens"],
            }
        ]
    )
    lines = validate_llm_json(payload)
    assert len(lines) == 1
    assert lines[0].model == "gpt-4o"
    assert lines[0].requests_per_month == 200_000


def test_validate_llm_json_rejects_invalid_schema():
    bad_payload = json.dumps([{"provider": "openai", "requests_per_month": -5}])
    with pytest.raises(ValidationError):
        validate_llm_json(bad_payload)


def test_validate_llm_json_rejects_empty_array():
    with pytest.raises(ValueError, match="empty"):
        validate_llm_json("[]")


def test_parse_workload_falls_back_when_key_missing(monkeypatch):
    monkeypatch.setattr(settings, "gemini_api_key", "")
    res = asyncio.run(parse_plain_english_workload("We run 40k chats/month on GPT-4o."))
    assert res.status == "fallback"
    assert res.lines == []
    assert res.message is not None


def test_parse_workload_returns_structured_output_via_langchain(monkeypatch):
    class _FakeStructuredLLM:
        async def ainvoke(self, messages):
            return WorkloadExtraction(
                lines=[
                    WorkloadLine(
                        name="Support Bot",
                        provider="openai",
                        model="gpt-4o",
                        requests_per_month=40_000,
                        avg_input_tokens=1000,
                        avg_output_tokens=300,
                        task_type="chat",
                        quality_requirement="good_enough",
                        repeated_prefix_share=0.5,
                        batch_eligible_share=0.0,
                        inferred_fields=["avg_input_tokens", "avg_output_tokens"],
                    )
                ]
            )

    monkeypatch.setattr(settings, "gemini_api_key", "test-key")
    monkeypatch.setattr(llm_intake_service, "_build_structured_llm", lambda: _FakeStructuredLLM())

    res = asyncio.run(parse_plain_english_workload("Support bot on GPT-4o, 40k chats/mo."))
    assert res.status == "ok"
    assert len(res.lines) == 1
    assert res.lines[0].model == "gpt-4o"


def test_parse_workload_falls_back_on_timeout(monkeypatch):
    class _SlowStructuredLLM:
        async def ainvoke(self, messages):
            await asyncio.sleep(1.0)

    monkeypatch.setattr(settings, "gemini_api_key", "test-key")
    monkeypatch.setattr(settings, "llm_timeout_seconds", 0.05)
    monkeypatch.setattr(llm_intake_service, "_build_structured_llm", lambda: _SlowStructuredLLM())

    res = asyncio.run(parse_plain_english_workload("Support bot on GPT-4o, 40k chats/mo."))
    assert res.status == "fallback"
    assert "timed out" in (res.message or "").lower()
