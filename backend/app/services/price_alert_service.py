from dataclasses import replace
from datetime import datetime, timezone
import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.config import settings
from app.models.catalog import MODEL_BY_ID, MODEL_CATALOG, ModelSpec
from app.models.db_models import ReportRecord
from app.models.schemas import WorkloadLine
from app.services.cost_engine_service import calculate_workload
from app.services.email_service import send_price_alert_email

OPENROUTER_MODELS_URL = "https://openrouter.ai/api/v1/models"

# Maps OpenRouter model IDs to our catalog model IDs
OPENROUTER_TO_CATALOG: dict[str, str] = {
    "openai/gpt-4o": "gpt-4o",
    "openai/gpt-4o-mini": "gpt-4o-mini",
    "openai/gpt-6.3-astra": "gpt-6.3-astra",
    "openai/gpt-6.2-sol": "gpt-6.2-sol",
    "openai/gpt-6-luna": "gpt-6-luna",
    "anthropic/claude-opus-5.5": "claude-opus-5-5",
    "anthropic/claude-sonnet-5.5": "claude-sonnet-5-5",
    "anthropic/claude-haiku-5.5": "claude-haiku-5-5",
    "google/gemini-3.8-flash": "gemini-3.8-flash",
    "google/gemini-3.5-flash-lite": "gemini-3.5-flash-lite",
    "mistralai/mistral-large-4": "mistral-large-4-0",
    "deepseek/deepseek-v4-pro": "deepseek-v4-pro",
    "deepseek/deepseek-flash": "deepseek-flash",
}


async def fetch_openrouter_prices() -> dict[str, ModelSpec]:
    """Fetch live per-token pricing from OpenRouter's free public API and return updated ModelSpecs."""
    overrides: dict[str, ModelSpec] = {}
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(OPENROUTER_MODELS_URL)
            resp.raise_for_status()
            data = resp.json().get("data", [])
    except (httpx.HTTPError, ValueError):
        return overrides

    for item in data:
        or_id = item.get("id", "")
        catalog_id = OPENROUTER_TO_CATALOG.get(or_id)
        if not catalog_id or catalog_id not in MODEL_BY_ID:
            continue
        pricing = item.get("pricing") or {}
        try:
            prompt_1m = float(pricing["prompt"]) * 1_000_000
            completion_1m = float(pricing["completion"]) * 1_000_000
            cache_raw = pricing.get("input_cache_read")
            cache_1m = float(cache_raw) * 1_000_000 if cache_raw is not None else MODEL_BY_ID[catalog_id].cache_read_per_1m
        except (KeyError, TypeError, ValueError):
            continue

        if prompt_1m >= 0 and completion_1m >= 0:
            overrides[catalog_id] = replace(
                MODEL_BY_ID[catalog_id],
                input_per_1m=prompt_1m,
                output_per_1m=completion_1m,
                cache_read_per_1m=cache_1m,
            )
    return overrides


async def run_price_alert_batch(
    session_maker: async_sessionmaker[AsyncSession],
    batch_size: int = 20,
    min_delta_usd: float = 10.0,
    price_overrides: dict[str, ModelSpec] | None = None,
) -> dict[str, int]:
    """Re-run at most `batch_size` oldest-checked reports and email users whose savings changed."""
    overrides = price_overrides if price_overrides is not None else await fetch_openrouter_prices()

    # Build effective catalog list for this batch without mutating global MODEL_CATALOG
    effective_catalog = [overrides.get(m.model, m) for m in MODEL_CATALOG]
    effective_by_id = {m.model: m for m in effective_catalog}

    stmt = (
        select(ReportRecord)
        .order_by(ReportRecord.last_price_checked_at.asc())
        .limit(batch_size)
    )

    checked = 0
    updated = 0
    emailed = 0
    now = datetime.now(timezone.utc)

    async with session_maker() as session:
        records = list((await session.execute(stmt)).scalars().all())
        for rec in records:
            checked += 1
            lines = [WorkloadLine.model_validate(item) for item in rec.workload_lines]
            new_calc = calculate_workload(
                lines,
                catalog_override=effective_catalog,
                by_id_override=effective_by_id,
            )
            old_savings = rec.monthly_savings
            rec.last_price_checked_at = now

            if abs(new_calc.monthly_savings - old_savings) >= min_delta_usd:
                updated += 1
                rec.current_monthly_spend = new_calc.current_monthly_spend
                rec.optimized_monthly_spend = new_calc.optimized_monthly_spend
                rec.monthly_savings = new_calc.monthly_savings
                rec.annual_savings = new_calc.annual_savings
                rec.savings_tier = new_calc.savings_tier
                rec.calculation_result = new_calc.model_dump()

                report_url = f"{settings.public_api_url.rstrip('/')}/r/{rec.id}"
                sent = await send_price_alert_email(
                    to_email=rec.email,
                    report_url=report_url,
                    old_savings=old_savings,
                    new_savings=new_calc.monthly_savings,
                )
                if sent:
                    emailed += 1

        await session.commit()

    return {
        "checked": checked,
        "updated": updated,
        "emailed": emailed,
        "models_synced": len(overrides),
    }
