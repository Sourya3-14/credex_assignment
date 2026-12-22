from fastapi import HTTPException

from app.db import get_pool
from app.models.schemas import SaveReportRequest, SaveReportResponse
from app.services.report_service import create_report


async def handle_save_report(body: SaveReportRequest) -> SaveReportResponse:
    """Save report + lead capture to Supabase Postgres via shared connection pool."""
    pool = get_pool()
    if pool is None:
        raise HTTPException(
            status_code=503,
            detail="Database is not configured. Set DATABASE_URL in backend/.env.",
        )
    try:
        return await create_report(pool, body)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
