import json
import time
from collections import defaultdict
from datetime import date
import httpx
from pydantic import TypeAdapter, ValidationError

from app.config import settings
from app.models.catalog import MODEL_BY_ID
from app.models.schemas import ParseWorkloadResponse, WorkloadLine

_WORKLOAD_LIST_ADAPTER = TypeAdapter(list[WorkloadLine])

# Simple in-memory guards for MVP (replaced by Redis at scale; see ARCHITECTURE.md)
_IP_TIMESTAMPS: dict[str, list[float]] = defaultdict(list)
_DAILY_SPEND: dict[str, float] = {"date": "", "usd": 0.0}

INTAKE_SYSTEM_PROMPT = f"""You extract LLM API workload specifications from plain-English descriptions.
Return ONLY a JSON array of workload lines matching the schema.
Valid model IDs: {", ".join(MODEL_BY_ID.keys())}.
If the user names a generic model family (e.g. "GPT-4-class" or "GPT-4o"), map it to "gpt-4o" (provider "openai").
If a field is not explicitly stated (e.g. avg_input_tokens, avg_output_tokens, repeated_prefix_share, batch_eligible_share, quality_requirement), infer a sensible default AND include that field's exact snake_case name in "inferred_fields".
Task types: chat, classification_extraction, summarisation, code_generation, rag_qa, agentic_multi_step.
Quality requirements: must_stay_frontier, good_enough, cheapest_that_works.
"""

GEMINI_RESPONSE_SCHEMA = {
    "type": "ARRAY",
    "items": {
        "type": "OBJECT",
        "properties": {
            "name": {"type": "STRING"},
            "provider": {"type": "STRING"},
            "model": {"type": "STRING"},
            "requests_per_month": {"type": "INTEGER"},
            "avg_input_tokens": {"type": "INTEGER"},
            "avg_output_tokens": {"type": "INTEGER"},
            "task_type": {
                "type": "STRING",
                "enum": [
                    "chat",
                    "classification_extraction",
                    "summarisation",
                    "code_generation",
                    "rag_qa",
                    "agentic_multi_step",
                ],
            },
            "quality_requirement": {
                "type": "STRING",
                "enum": ["must_stay_frontier", "good_enough", "cheapest_that_works"],
            },
            "repeated_prefix_share": {"type": "NUMBER"},
            "batch_eligible_share": {"type": "NUMBER"},
            "inferred_fields": {"type": "ARRAY", "items": {"type": "STRING"}},
        },
        "required": [
            "name",
            "provider",
            "model",
            "requests_per_month",
            "avg_input_tokens",
            "avg_output_tokens",
            "task_type",
            "quality_requirement",
            "repeated_prefix_share",
            "batch_eligible_share",
            "inferred_fields",
        ],
    },
}


def _check_rate_limit(client_ip: str) -> bool:
    now = time.time()
    cutoff = now - 3600
    recent = [ts for ts in _IP_TIMESTAMPS[client_ip] if ts > cutoff]
    if len(recent) >= settings.rate_limit_per_hour:
        _IP_TIMESTAMPS[client_ip] = recent
        return False
    recent.append(now)
    _IP_TIMESTAMPS[client_ip] = recent
    return True


def _check_daily_cap() -> bool:
    today = date.today().isoformat()
    if _DAILY_SPEND["date"] != today:
        _DAILY_SPEND["date"] = today
        _DAILY_SPEND["usd"] = 0.0
    return float(_DAILY_SPEND["usd"]) < settings.daily_llm_spend_cap_usd


def _record_spend(input_tokens: int, output_tokens: int) -> None:
    # Gemini 3.5 Flash-Lite: $0.30 / 1M input, $2.50 / 1M output
    cost = (input_tokens * 0.30 + output_tokens * 2.50) / 1_000_000
    _DAILY_SPEND["usd"] = float(_DAILY_SPEND["usd"]) + cost


def validate_llm_json(raw_text: str) -> list[WorkloadLine]:
    """Parse and validate raw LLM JSON text against WorkloadLine schema."""
    data = json.loads(raw_text)
    lines = _WORKLOAD_LIST_ADAPTER.validate_python(data)
    if not lines:
        raise ValueError("LLM returned an empty workload list.")
    return lines


async def parse_plain_english_workload(
    description: str,
    client_ip: str = "127.0.0.1",
) -> ParseWorkloadResponse:
    """Call Gemini 3.5 Flash-Lite to extract structured workload lines, with graceful fallback."""
    if not settings.gemini_api_key or settings.gemini_api_key == "your_gemini_api_key_here":
        return ParseWorkloadResponse(
            status="fallback",
            message="AI intake is not configured. Please fill out the manual workload form.",
        )

    if not _check_rate_limit(client_ip):
        return ParseWorkloadResponse(
            status="fallback",
            message="Hourly AI intake limit reached for your IP. Please use the manual form.",
        )

    if not _check_daily_cap():
        return ParseWorkloadResponse(
            status="fallback",
            message="Daily AI budget cap reached. Please use the manual workload form.",
        )

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{settings.gemini_model}:generateContent?key={settings.gemini_api_key}"
    )
    payload = {
        "systemInstruction": {"parts": [{"text": INTAKE_SYSTEM_PROMPT}]},
        "contents": [{"role": "user", "parts": [{"text": description}]}],
        "generationConfig": {
            "temperature": 0.1,
            "maxOutputTokens": 800,
            "responseMimeType": "application/json",
            "responseSchema": GEMINI_RESPONSE_SCHEMA,
        },
    }

    try:
        async with httpx.AsyncClient(timeout=settings.llm_timeout_seconds) as client:
            resp = await client.post(url, json=payload)
            resp.raise_for_status()
            body = resp.json()

        usage = body.get("usageMetadata", {})
        _record_spend(
            int(usage.get("promptTokenCount", 400)),
            int(usage.get("candidatesTokenCount", 300)),
        )

        raw_text = body["candidates"][0]["content"]["parts"][0]["text"]
        lines = validate_llm_json(raw_text)
        return ParseWorkloadResponse(
            status="ok",
            lines=lines,
            model_used=settings.gemini_model,
        )
    except (httpx.TimeoutException, httpx.HTTPError):
        return ParseWorkloadResponse(
            status="fallback",
            message="AI intake timed out or could not be reached. Please use the manual form.",
        )
    except (KeyError, IndexError, ValueError, json.JSONDecodeError, ValidationError):
        return ParseWorkloadResponse(
            status="fallback",
            message="AI returned an unexpected format. Please enter your workload manually.",
        )
