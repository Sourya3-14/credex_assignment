import asyncio
import json
import pytest
from pydantic import ValidationError

from app.config import settings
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
