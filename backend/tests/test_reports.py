import asyncio
from datetime import datetime, timezone
from types import SimpleNamespace
from fastapi.testclient import TestClient

from app.controllers import report_controller
from app.main import app
from app.models.db_models import ReportRecord
from app.models.schemas import SaveReportRequest, WorkloadLine
from app.services import report_service


class _FakeExecuteResult:
    def __init__(self, row):
        self._row = row

    def first(self):
        return self._row


class _FakeAsyncSession:
    def __init__(self, store: dict[str, ReportRecord]):
        self._store = store
        self._pending: list[ReportRecord] = []

    def add(self, record: ReportRecord):
        self._pending.append(record)

    async def commit(self):
        for rec in self._pending:
            if rec.created_at is None:
                rec.created_at = datetime.now(timezone.utc)
            self._store[rec.id] = rec
        self._pending.clear()

    async def execute(self, stmt):
        # Extract report_id from WHERE clause parameter in SQLAlchemy select()
        compiled_params = stmt.compile().params
        report_id = next(iter(compiled_params.values()))
        rec = self._store.get(report_id)
        if rec is None:
            return _FakeExecuteResult(None)
        # Return only the 4 public columns selected by get_public_report
        row = SimpleNamespace(
            id=rec.id,
            created_at=rec.created_at,
            workload_lines=rec.workload_lines,
            calculation_result=rec.calculation_result,
        )
        return _FakeExecuteResult(row)

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return False


class _FakeSessionMaker:
    def __init__(self):
        self.store: dict[str, ReportRecord] = {}

    def __call__(self):
        return _FakeAsyncSession(self.store)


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
    fake_session_maker = _FakeSessionMaker()

    async def _fake_email(**kwargs):
        return True

    monkeypatch.setattr(report_service, "send_report_email", _fake_email)

    saved = asyncio.run(report_service.create_report(fake_session_maker, _sample_save_request()))
    assert saved.email_sent is True
    assert saved.calculation.monthly_savings > 0

    public = asyncio.run(report_service.get_public_report(fake_session_maker, saved.report_id))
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
    fake_session_maker = _FakeSessionMaker()

    async def _fake_email(**kwargs):
        return False

    monkeypatch.setattr(report_service, "send_report_email", _fake_email)
    saved = asyncio.run(report_service.create_report(fake_session_maker, _sample_save_request()))
    monkeypatch.setattr(report_controller, "get_session_maker", lambda: fake_session_maker)

    client = TestClient(app)
    res = client.get(f"/r/{saved.report_id}")
    assert res.status_code == 200
    assert 'property="og:image"' in res.text
    assert 'name="twitter:card" content="summary_large_image"' in res.text
    assert "founder@acme.ai" not in res.text
    assert "Acme AI" not in res.text


def test_og_image_endpoint_returns_valid_png(monkeypatch):
    fake_session_maker = _FakeSessionMaker()

    async def _fake_email(**kwargs):
        return False

    monkeypatch.setattr(report_service, "send_report_email", _fake_email)
    saved = asyncio.run(report_service.create_report(fake_session_maker, _sample_save_request()))
    monkeypatch.setattr(report_controller, "get_session_maker", lambda: fake_session_maker)

    client = TestClient(app)
    res = client.get(f"/api/og/{saved.report_id}")
    assert res.status_code == 200
    assert res.headers["content-type"] == "image/png"
    assert res.content[:8] == b"\x89PNG\r\n\x1a\n"


def test_get_public_report_404_when_not_found(monkeypatch):
    fake_session_maker = _FakeSessionMaker()
    monkeypatch.setattr(report_controller, "get_session_maker", lambda: fake_session_maker)

    client = TestClient(app)
    res = client.get("/api/reports/does-not-exist")
    assert res.status_code == 404
