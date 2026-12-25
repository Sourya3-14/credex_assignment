from datetime import datetime
from sqlalchemy import DateTime, Float, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class ReportRecord(Base):
    """ORM model for saved cost optimization reports and optional lead capture."""

    __tablename__ = "reports"

    id: Mapped[str] = mapped_column(Text, primary_key=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True, nullable=False
    )
    email: Mapped[str] = mapped_column(Text, nullable=False)
    company_name: Mapped[str | None] = mapped_column(Text, nullable=True)
    role: Mapped[str | None] = mapped_column(Text, nullable=True)
    spend_band: Mapped[str | None] = mapped_column(Text, nullable=True)
    current_monthly_spend: Mapped[float] = mapped_column(Float, nullable=False)
    optimized_monthly_spend: Mapped[float] = mapped_column(Float, nullable=False)
    monthly_savings: Mapped[float] = mapped_column(Float, nullable=False)
    annual_savings: Mapped[float] = mapped_column(Float, nullable=False)
    savings_tier: Mapped[str] = mapped_column(Text, nullable=False)
    workload_lines: Mapped[list] = mapped_column(JSONB, nullable=False)
    calculation_result: Mapped[dict] = mapped_column(JSONB, nullable=False)
    last_price_checked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True, nullable=False
    )
