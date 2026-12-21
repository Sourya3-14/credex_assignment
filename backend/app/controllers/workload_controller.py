from fastapi import HTTPException, Request

from app.models.schemas import (
    CalculateRequest,
    CalculateResponse,
    ParseWorkloadRequest,
    ParseWorkloadResponse,
)
from app.services.cost_engine_service import calculate_workload
from app.services.llm_intake_service import parse_plain_english_workload


async def handle_parse_workload(
    body: ParseWorkloadRequest,
    request: Request,
) -> ParseWorkloadResponse:
    """Controller for plain-English intake -> structured workload lines."""
    client_ip = request.client.host if request.client else "127.0.0.1"
    return await parse_plain_english_workload(body.description, client_ip=client_ip)


async def handle_calculate(body: CalculateRequest) -> CalculateResponse:
    """Controller for deterministic cost calculation."""
    try:
        return calculate_workload(body.lines)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
