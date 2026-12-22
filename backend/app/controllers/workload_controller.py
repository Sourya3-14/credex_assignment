from fastapi import HTTPException

from app.models.schemas import (
    CalculateRequest,
    CalculateResponse,
    ParseWorkloadRequest,
    ParseWorkloadResponse,
)
from app.services.cost_engine_service import calculate_workload
from app.services.llm_intake_service import parse_plain_english_workload


async def handle_parse_workload(body: ParseWorkloadRequest) -> ParseWorkloadResponse:
    """Controller for plain-English intake -> structured workload lines."""
    return await parse_plain_english_workload(body.description)


async def handle_calculate(body: CalculateRequest) -> CalculateResponse:
    """Controller for deterministic cost calculation."""
    try:
        return calculate_workload(body.lines)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
