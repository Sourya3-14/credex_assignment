import asyncio
import json
from datetime import datetime, timezone
from fastapi.testclient import TestClient

from app.controllers import report_controller
from app.main import app
from app.models.schemas import SaveReportRequest, WorkloadLine
from app.services import report_service


class _FakeConn:
    def __init__(self, store: dict):
        self.store = store

    async def execute(self, query: str, *args):
        report_id = args[0]
        self.store[report_id] = {
            "id": report_id,
            "created_at": datetime.now(timezone.utc),
            "email": args[1],
            "company_name": args[2],
            "workload_lines": json.loads(args[10]),
            "calculation_result": json.loads(args[11]),
        }

    async def fetchrow(self, query: str, report_id: str):
        row = self.store.get(report_id)
        if not row:
            return None
        # Return only public columns (simulating SQL SELECT id, created_at, workload_lines, calculation_result)
        return {
            "id": row["id"],
            "created_at": row["created_at"],
            "workload_lines": row["workload_lines"],
            "calculation_result": row["calculation_result"],
        }


class _AcquireCtx:
    def __init__(self, conn: _FakeConn):
        self.conn = conn

    async def __aenter__(self):
        return self.conn

    async def __aexit__(self, exc_type, exc, tb):
        return False


class _FakePool:
    def __init__(self):
        self.store: dict = {}

    def acquire(self):
        return _AcquireCtx(_FakeConn(self.store))


def _sample_save_request() -> SaveReportRequest:
    return SaveReportRequest(
        email="founder@acme.ai",
        company_name="Acme AI",
        role="CTO",
        spend_band="$1k-$5k/mo",
        lines=[
            WorkloadLine(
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
        ],
    )


def test_create_and_get_public_report_strips_pii(monkeypatch):
    fake_pool = _FakePool()

    async def _fake_email(**kwargs):
        return True

    monkeypatch.setattr(report_service, "send_report_email", _fake_email)

    saved = asyncio.run(report_service.create_report(fake_pool, _sample_save_request()))
    assert saved.email_sent is True
    assert saved.calculation.monthly_savings > 0

    public = asyncio.run(report_service.get_public_report(fake_pool, saved.report_id))
    assert public is not None
    dumped = public.model_dump()
    assert "email" not in dumped
    assert "company_name" not in dumped
    assert dumped["calculation"]["monthly_savings"] == saved.calculation.monthly_savings


def test_save_report_returns_503_when_db_not_configured():
    client = TestClient(app)
    res = client.post("/api/reports", json=_sample_save_request().model_dump())
    assert res.status_code == 503


def test_share_page_renders_og_meta_tags_without_pii(monkeypatch):
    fake_pool = _FakePool()

    async def _fake_email(**kwargs):
        return False

    monkeypatch.setattr(report_service, "send_report_email", _fake_email)
    saved = asyncio.run(report_service.create_report(fake_pool, _sample_save_request()))
    monkeypatch.setattr(report_controller, "get_pool", lambda: fake_pool)

    client = TestClient(app)
    res = client.get(f"/r/{saved.report_id}")
    assert res.status_code == 200
    assert 'property="og:image"' in res.text
    assert 'name="twitter:card" content="summary_large_image"' in res.text
    assert "founder@acme.ai" not in res.text
    assert "Acme AI" not in res.text


def test_og_image_endpoint_returns_valid_png(monkeypatch):
    fake_pool = _FakePool()

    async def _fake_email(**kwargs):
        return False

    monkeypatch.setattr(report_service, "send_report_email", _fake_email)
    saved = asyncio.run(report_service.create_report(fake_pool, _sample_save_request()))
    monkeypatch.setattr(report_controller, "get_pool", lambda: fake_pool)

    client = TestClient(app)
    res = client.get(f"/api/og/{saved.report_id}")
    assert res.status_code == 200
    assert res.headers["content-type"] == "image/png"
    assert res.content[:8] == b"\x89PNG\r\n\x1a\n"


def test_get_public_report_404_when_not_found(monkeypatch):
    fake_pool = _FakePool()
    monkeypatch.setattr(report_controller, "get_pool", lambda: fake_pool)

    client = TestClient(app)
    res = client.get("/api/reports/does-not-exist")
    assert res.status_code == 404
