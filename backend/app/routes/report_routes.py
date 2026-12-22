from fastapi import APIRouter, Request

from app.config import settings
from app.controllers.report_controller import handle_save_report
from app.limiter import limiter
from app.models.schemas import SaveReportRequest, SaveReportResponse

router = APIRouter(tags=["reports"])


@router.post("/api/reports", response_model=SaveReportResponse)
@limiter.limit(f"{settings.report_rate_limit_per_hour}/hour")
async def save_report_route(
    request: Request,
    body: SaveReportRequest,
) -> SaveReportResponse:
    """Save report + optional lead capture and email the shareable link."""
    return await handle_save_report(body)
