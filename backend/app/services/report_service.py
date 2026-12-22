import json
import secrets
import asyncpg

from app.config import settings
from app.models.schemas import (
    CalculateResponse,
    PublicReportResponse,
    SaveReportRequest,
    SaveReportResponse,
    WorkloadLine,
)
from app.services.cost_engine_service import calculate_workload
from app.services.email_service import send_report_email


async def create_report(pool: asyncpg.Pool, body: SaveReportRequest) -> SaveReportResponse:
    """Compute deterministic cost server-side, persist report to Supabase, and email link."""
    calculation = calculate_workload(body.lines)
    report_id = secrets.token_urlsafe(8)
    lines_json = json.dumps([line.model_dump() for line in body.lines])
    calc_json = calculation.model_dump_json()

    async with pool.acquire() as conn:
        await conn.execute(
            """
            INSERT INTO reports (
                id, email, company_name, role, spend_band,
                current_monthly_spend, optimized_monthly_spend,
                monthly_savings, annual_savings, savings_tier,
                workload_lines, calculation_result
            )
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11::jsonb, $12::jsonb)
            """,
            report_id,
            body.email.strip(),
            body.company_name.strip() if body.company_name else None,
            body.role.strip() if body.role else None,
            body.spend_band.strip() if body.spend_band else None,
            calculation.current_monthly_spend,
            calculation.optimized_monthly_spend,
            calculation.monthly_savings,
            calculation.annual_savings,
            calculation.savings_tier,
            lines_json,
            calc_json,
        )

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


async def get_public_report(pool: asyncpg.Pool, report_id: str) -> PublicReportResponse | None:
    """Fetch public report fields only (email and company_name are never queried or returned)."""
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            SELECT id, created_at, workload_lines, calculation_result
            FROM reports
            WHERE id = $1
            """,
            report_id,
        )

    if row is None:
        return None

    raw_lines = row["workload_lines"]
    raw_calc = row["calculation_result"]
    lines_data = json.loads(raw_lines) if isinstance(raw_lines, str) else raw_lines
    calc_data = json.loads(raw_calc) if isinstance(raw_calc, str) else raw_calc

    return PublicReportResponse(
        report_id=row["id"],
        created_at=row["created_at"].isoformat(),
        workload_lines=[WorkloadLine.model_validate(item) for item in lines_data],
        calculation=CalculateResponse.model_validate(calc_data),
    )
