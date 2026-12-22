from fastapi import APIRouter, Request

from app.config import settings
from app.controllers.workload_controller import handle_calculate, handle_parse_workload
from app.limiter import limiter
from app.models.schemas import (
    CalculateRequest,
    CalculateResponse,
    ParseWorkloadRequest,
    ParseWorkloadResponse,
)

router = APIRouter(prefix="/api", tags=["workload"])


@router.post("/parse-workload", response_model=ParseWorkloadResponse)
@limiter.limit(f"{settings.rate_limit_per_hour}/hour")
async def parse_workload_route(
    request: Request,
    body: ParseWorkloadRequest,
) -> ParseWorkloadResponse:
    """Accept plain-English workload text and return structured lines for user review."""
    return await handle_parse_workload(body)


@router.post("/calculate", response_model=CalculateResponse)
async def calculate_route(body: CalculateRequest) -> CalculateResponse:
    """Run deterministic cost optimization on user-confirmed workload lines."""
    return await handle_calculate(body)
