from fastapi import APIRouter, Request

from app.controllers.workload_controller import handle_calculate, handle_parse_workload
from app.models.schemas import (
    CalculateRequest,
    CalculateResponse,
    ParseWorkloadRequest,
    ParseWorkloadResponse,
)

router = APIRouter(prefix="/api", tags=["workload"])


@router.post("/parse-workload", response_model=ParseWorkloadResponse)
async def parse_workload_route(
    body: ParseWorkloadRequest,
    request: Request,
) -> ParseWorkloadResponse:
    """Accept plain-English workload text and return structured lines for user review."""
    return await handle_parse_workload(body, request)


@router.post("/calculate", response_model=CalculateResponse)
async def calculate_route(body: CalculateRequest) -> CalculateResponse:
    """Run deterministic cost optimization on user-confirmed workload lines."""
    return await handle_calculate(body)
