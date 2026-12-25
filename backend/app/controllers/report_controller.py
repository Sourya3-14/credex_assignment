import html
from fastapi import HTTPException
from fastapi.responses import HTMLResponse, Response

from app.config import settings
from app.db import get_session_maker
from app.models.schemas import PublicReportResponse, SaveReportRequest, SaveReportResponse
from app.services.og_image_service import render_og_image
from app.services.price_alert_service import run_price_alert_batch
from app.services.report_service import create_report, get_public_report


def _require_session_maker():
    session_maker = get_session_maker()
    if session_maker is None:
        raise HTTPException(
            status_code=503,
            detail="Database is not configured. Set DATABASE_URL in backend/.env.",
        )
    return session_maker


async def handle_save_report(body: SaveReportRequest) -> SaveReportResponse:
    """Save report + lead capture to Supabase Postgres via SQLAlchemy async session pool."""
    session_maker = _require_session_maker()
    try:
        return await create_report(session_maker, body)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


async def handle_get_public_report(report_id: str) -> PublicReportResponse:
    """Fetch public report JSON (email and company_name stripped)."""
    session_maker = _require_session_maker()
    report = await get_public_report(session_maker, report_id)
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found.")
    return report


async def handle_render_share_page(report_id: str) -> HTMLResponse:
    """Serve SSR Open Graph + Twitter card tags for social crawlers and redirect humans to React."""
    report = await handle_get_public_report(report_id)
    calc = report.calculation
    api_base = settings.public_api_url.rstrip("/")
    app_base = settings.public_app_url.rstrip("/")

    og_image_url = f"{api_base}/api/og/{report.report_id}"
    share_url = f"{api_base}/r/{report.report_id}"
    frontend_url = f"{app_base}/r/{report.report_id}"

    if calc.savings_tier == "already_efficient":
        title = "LLM Cost Report: Already Efficient Setup"
    else:
        title = f"Save ${calc.monthly_savings:,.0f}/mo (${calc.annual_savings:,.0f}/yr) on LLM APIs"

    description = (
        f"Current spend ${calc.current_monthly_spend:,.0f}/mo -> "
        f"Optimized ${calc.optimized_monthly_spend:,.0f}/mo via Meterline LLM Cost Optimizer."
    )

    escaped_title = html.escape(title, quote=True)
    escaped_desc = html.escape(description, quote=True)
    escaped_img = html.escape(og_image_url, quote=True)
    escaped_share = html.escape(share_url, quote=True)
    escaped_frontend = html.escape(frontend_url, quote=True)

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>{escaped_title}</title>
  <meta name="description" content="{escaped_desc}" />
  <meta property="og:type" content="website" />
  <meta property="og:url" content="{escaped_share}" />
  <meta property="og:title" content="{escaped_title}" />
  <meta property="og:description" content="{escaped_desc}" />
  <meta property="og:image" content="{escaped_img}" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{escaped_title}" />
  <meta name="twitter:description" content="{escaped_desc}" />
  <meta name="twitter:image" content="{escaped_img}" />
  <meta http-equiv="refresh" content="0;url={escaped_frontend}" />
</head>
<body>
  <p>Redirecting to <a href="{escaped_frontend}">your LLM cost report</a>...</p>
  <script>window.location.replace({frontend_url!r});</script>
</body>
</html>"""
    return HTMLResponse(content=page, status_code=200)


async def handle_get_og_image(report_id: str) -> Response:
    """Return dynamically generated 1200x630 PNG Open Graph card."""
    report = await handle_get_public_report(report_id)
    png_bytes = render_og_image(report)
    return Response(
        content=png_bytes,
        media_type="image/png",
        headers={"Cache-Control": "public, max-age=86400, immutable"},
    )


async def handle_run_price_alerts(admin_secret: str | None, batch_size: int) -> dict[str, int]:
    """Run one bounded batch (default 20) of price-change checks on saved reports."""
    if not settings.admin_secret or admin_secret != settings.admin_secret:
        raise HTTPException(status_code=403, detail="Invalid or missing X-Admin-Secret.")
    session_maker = _require_session_maker()
    return await run_price_alert_batch(session_maker, batch_size=batch_size)
