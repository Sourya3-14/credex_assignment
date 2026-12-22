import secrets
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.config import settings
from app.models.db_models import ReportRecord
from app.models.schemas import (
    CalculateResponse,
    PublicReportResponse,
    SaveReportRequest,
    SaveReportResponse,
    WorkloadLine,
)
from app.services.cost_engine_service import calculate_workload
from app.services.email_service import send_report_email


async def create_report(
    session_maker: async_sessionmaker[AsyncSession],
    body: SaveReportRequest,
) -> SaveReportResponse:
    """Compute deterministic cost server-side, persist via SQLAlchemy ORM, and email link."""
    calculation = calculate_workload(body.lines)
    report_id = secrets.token_urlsafe(8)

    record = ReportRecord(
        id=report_id,
        email=body.email.strip(),
        company_name=body.company_name.strip() if body.company_name else None,
        role=body.role.strip() if body.role else None,
        spend_band=body.spend_band.strip() if body.spend_band else None,
        current_monthly_spend=calculation.current_monthly_spend,
        optimized_monthly_spend=calculation.optimized_monthly_spend,
        monthly_savings=calculation.monthly_savings,
        annual_savings=calculation.annual_savings,
        savings_tier=calculation.savings_tier,
        workload_lines=[line.model_dump() for line in body.lines],
        calculation_result=calculation.model_dump(),
    )

    async with session_maker() as session:
        session.add(record)
        await session.commit()

    public_url = f"{settings.public_api_url.rstrip('/')}/r/{report_id}"
    email_sent = await send_report_email(
        to_email=body.email.strip(),
        report_url=public_url,
        monthly_savings=calculation.monthly_savings,
        annual_savings=calculation.annual_savings,
    )

    return SaveReportResponse(
        report_id=report_id,
        public_url=public_url,
        email_sent=email_sent,
        calculation=calculation,
    )


async def get_public_report(
    session_maker: async_sessionmaker[AsyncSession],
    report_id: str,
) -> PublicReportResponse | None:
    """Fetch public report fields via SQLAlchemy ORM (email and company_name excluded)."""
    stmt = select(
        ReportRecord.id,
        ReportRecord.created_at,
        ReportRecord.workload_lines,
        ReportRecord.calculation_result,
    ).where(ReportRecord.id == report_id)

    async with session_maker() as session:
        row = (await session.execute(stmt)).first()

    if row is None:
        return None

    return PublicReportResponse(
        report_id=row.id,
        created_at=row.created_at.isoformat(),
        workload_lines=[WorkloadLine.model_validate(item) for item in row.workload_lines],
        calculation=CalculateResponse.model_validate(row.calculation_result),
    )
