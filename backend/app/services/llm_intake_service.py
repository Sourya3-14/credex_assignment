import asyncio
import json
import logging
from datetime import date
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import TypeAdapter, ValidationError

from app.config import settings
from app.models.catalog import MODEL_BY_ID
from app.models.schemas import ParseWorkloadResponse, WorkloadExtraction, WorkloadLine

logger = logging.getLogger(__name__)
_WORKLOAD_LIST_ADAPTER = TypeAdapter(list[WorkloadLine])

# Daily LLM spend guard (USD)
_DAILY_SPEND: dict[str, float | str] = {"date": "", "usd": 0.0}

INTAKE_SYSTEM_PROMPT = f"""You extract LLM API workload specifications from plain-English descriptions.
Return structured workload lines matching the schema.
Valid model IDs: {", ".join(MODEL_BY_ID.keys())}.
If the user names a generic model family (e.g. "GPT-4-class" or "GPT-4o"), map it to "gpt-4o" (provider "openai").
If a field is not explicitly stated (e.g. avg_input_tokens, avg_output_tokens, repeated_prefix_share, batch_eligible_share, quality_requirement), infer a sensible default AND include that field's exact snake_case name in "inferred_fields".
Task types: chat, classification_extraction, summarisation, code_generation, rag_qa, agentic_multi_step.
Quality requirements: must_stay_frontier, good_enough, cheapest_that_works.
"""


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
    """Parse and validate raw JSON text against WorkloadLine schema."""
    data = json.loads(raw_text)
    if isinstance(data, dict) and "lines" in data:
        return WorkloadExtraction.model_validate(data).lines
    lines = _WORKLOAD_LIST_ADAPTER.validate_python(data)
    if not lines:
        raise ValueError("LLM returned an empty workload list.")
    return lines


def _build_structured_llm():
    # Google GenAI API requires server-side request deadline >= 10s
    api_timeout = max(10.0, settings.llm_timeout_seconds)
    llm = ChatGoogleGenerativeAI(
        model=settings.gemini_model,
        google_api_key=settings.gemini_api_key,
        max_output_tokens=800,
        timeout=api_timeout,
    )
    return llm.with_structured_output(WorkloadExtraction)


async def parse_plain_english_workload(description: str) -> ParseWorkloadResponse:
    """Use LangChain + Gemini with structured output to extract workload lines, with graceful fallback."""
    if not settings.gemini_api_key or settings.gemini_api_key == "your_gemini_api_key_here":
        return ParseWorkloadResponse(
            status="fallback",
            message="AI intake is not configured. Please fill out the manual workload form.",
        )

    if not _check_daily_cap():
        return ParseWorkloadResponse(
            status="fallback",
            message="Daily AI budget cap reached. Please use the manual form.",
        )

    try:
        structured_llm = _build_structured_llm()
        result: WorkloadExtraction = await asyncio.wait_for(
            structured_llm.ainvoke(
                [
                    ("system", INTAKE_SYSTEM_PROMPT),
                    ("human", description),
                ]
            ),
            timeout=settings.llm_timeout_seconds,
        )

        # Conservative token accounting when structured output wrapper omits raw usage metadata
        _record_spend(input_tokens=450, output_tokens=300)

        return ParseWorkloadResponse(
            status="ok",
            lines=result.lines,
            model_used=settings.gemini_model,
        )
    except asyncio.TimeoutError:
        return ParseWorkloadResponse(
            status="fallback",
            message="AI intake timed out. Please use the manual form.",
        )
    except (ValidationError, ValueError, Exception) as exc:
        logger.warning("LLM intake fallback triggered: %s: %s", type(exc).__name__, exc)
        return ParseWorkloadResponse(
            status="fallback",
            message="AI intake could not parse your description. Please use the manual form.",
        )
