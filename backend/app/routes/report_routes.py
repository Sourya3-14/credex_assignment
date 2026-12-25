from fastapi import APIRouter, Header, Query, Request
from fastapi.responses import HTMLResponse, Response

from app.config import settings
from app.controllers.report_controller import (
    handle_get_og_image,
    handle_get_public_report,
    handle_render_share_page,
    handle_run_price_alerts,
    handle_save_report,
)
from app.limiter import limiter
from app.models.schemas import PublicReportResponse, SaveReportRequest, SaveReportResponse

router = APIRouter(tags=["reports"])


@router.post("/api/reports", response_model=SaveReportResponse)
@limiter.limit(f"{settings.report_rate_limit_per_hour}/hour")
async def save_report_route(
    request: Request,
    body: SaveReportRequest,
) -> SaveReportResponse:
    """Save report + optional lead capture and email the shareable link."""
    return await handle_save_report(body)


@router.get("/api/reports/{report_id}", response_model=PublicReportResponse)
async def get_public_report_route(report_id: str) -> PublicReportResponse:
    """Fetch public report data with PII stripped."""
    return await handle_get_public_report(report_id)


@router.get("/r/{report_id}", response_class=HTMLResponse)
async def share_report_page_route(report_id: str) -> HTMLResponse:
    """SSR Open Graph metadata page for social crawlers + human redirect."""
    return await handle_render_share_page(report_id)


@router.get("/api/og/{report_id}")
async def og_image_route(report_id: str) -> Response:
    """Dynamically generated 1200x630 Open Graph PNG card."""
    return await handle_get_og_image(report_id)


@router.post("/api/admin/price-alerts")
async def price_alerts_route(
    x_admin_secret: str | None = Header(default=None),
    batch_size: int = Query(default=20, ge=1, le=50),
) -> dict[str, int]:
    """Re-run a bounded batch of saved reports against live OpenRouter pricing."""
    return await handle_run_price_alerts(x_admin_secret, batch_size)
