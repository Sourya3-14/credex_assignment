import asyncio
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from fastapi.testclient import TestClient

from app.config import settings
from app.main import app
from app.models.catalog import MODEL_BY_ID
from app.models.db_models import ReportRecord
from app.models.schemas import WorkloadLine
from app.services import price_alert_service


class _FakeScalars:
    def __init__(self, items):
        self._items = items

    def all(self):
        return self._items


class _FakeResult:
    def __init__(self, items):
        self._items = items

    def scalars(self):
        return _FakeScalars(self._items)


class _FakeAlertSession:
    def __init__(self, records: list[ReportRecord]):
        self._records = records

    async def execute(self, stmt):
        limit = stmt._limit_clause.value if stmt._limit_clause is not None else len(self._records)
        ordered = sorted(self._records, key=lambda r: r.last_price_checked_at)
        return _FakeResult(ordered[:limit])

    async def commit(self):
        return None

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return False


class _FakeAlertSessionMaker:
    def __init__(self, records: list[ReportRecord]):
        self.records = records

    def __call__(self):
        return _FakeAlertSession(self.records)


def _make_record(report_id: str, hours_ago: int, monthly_savings: float) -> ReportRecord:
    line = WorkloadLine(
        name="Support Bot",
        provider="openai",
        model="gpt-6.3-astra",
        requests_per_month=40_000,
        avg_input_tokens=1500,
        avg_output_tokens=500,
        task_type="chat",
        quality_requirement="good_enough",
        repeated_prefix_share=0.5,
        batch_eligible_share=0.2,
    )
    return ReportRecord(
        id=report_id,
        created_at=datetime.now(timezone.utc) - timedelta(days=1),
        last_price_checked_at=datetime.now(timezone.utc) - timedelta(hours=hours_ago),
        email=f"{report_id}@acme.ai",
        current_monthly_spend=1280.0,
        optimized_monthly_spend=1280.0 - monthly_savings,
        monthly_savings=monthly_savings,
        annual_savings=monthly_savings * 12,
        savings_tier="high_savings",
        workload_lines=[line.model_dump()],
        calculation_result={},
    )


def test_price_alerts_requires_valid_admin_secret(monkeypatch):
    monkeypatch.setattr(settings, "admin_secret", "super-secret")
    client = TestClient(app)
    res = client.post("/api/admin/price-alerts", headers={"X-Admin-Secret": "wrong"})
    assert res.status_code == 403


def test_price_alert_batch_limits_count_and_emails_only_significant_changes(monkeypatch):
    # Create 4 records; batch_size=2 should only check the 2 oldest (r1, r2)
    r1 = _make_record("r1", hours_ago=10, monthly_savings=1219.99)
    r2 = _make_record("r2", hours_ago=8, monthly_savings=500.00)  # Old savings off by >$10 -> triggers email
    r3 = _make_record("r3", hours_ago=2, monthly_savings=500.00)
    r4 = _make_record("r4", hours_ago=1, monthly_savings=500.00)

    emailed_to: list[str] = []

    async def _fake_alert_email(to_email: str, **kwargs):
        emailed_to.append(to_email)
        return True

    monkeypatch.setattr(price_alert_service, "send_price_alert_email", _fake_alert_email)

    # Simulate a price drop on gpt-6.3-astra or keep catalog override simple
    overrides = {
        "gpt-6.2-sol": replace(MODEL_BY_ID["gpt-6.2-sol"], input_per_1m=1.00, output_per_1m=5.00)
    }

    session_maker = _FakeAlertSessionMaker([r1, r2, r3, r4])
    summary = asyncio.run(
        price_alert_service.run_price_alert_batch(
            session_maker,
            batch_size=2,
            min_delta_usd=10.0,
            price_overrides=overrides,
        )
    )

    assert summary["checked"] == 2
    assert summary["updated"] == 2
    assert summary["emailed"] == 2
    assert set(emailed_to) == {"r1@acme.ai", "r2@acme.ai"}


def test_has_price_changed_detects_diffs_only():
    same = {"gpt-6.2-sol": replace(MODEL_BY_ID["gpt-6.2-sol"])}
    assert price_alert_service._has_price_changed(same) is False

    dropped = {"gpt-6.2-sol": replace(MODEL_BY_ID["gpt-6.2-sol"], input_per_1m=1.00)}
    assert price_alert_service._has_price_changed(dropped) is True
