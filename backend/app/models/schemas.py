from typing import Literal
from pydantic import BaseModel, Field

TaskType = Literal[
    "chat",
    "classification_extraction",
    "summarisation",
    "code_generation",
    "rag_qa",
    "agentic_multi_step",
]

QualityRequirement = Literal[
    "must_stay_frontier",
    "good_enough",
    "cheapest_that_works",
]

QualityTier = Literal["frontier", "strong", "basic"]


class WorkloadLine(BaseModel):
    """Single LLM workload line reviewed/edited by the user."""

    name: str = Field(default="Workload", min_length=1, max_length=120)
    provider: str = Field(..., min_length=1)
    model: str = Field(..., min_length=1)
    requests_per_month: int = Field(..., ge=1)
    avg_input_tokens: int = Field(..., ge=1)
    avg_output_tokens: int = Field(..., ge=1)
    task_type: TaskType
    quality_requirement: QualityRequirement
    repeated_prefix_share: float = Field(default=0.0, ge=0.0, le=1.0)
    batch_eligible_share: float = Field(default=0.0, ge=0.0, le=1.0)
    inferred_fields: list[str] = Field(default_factory=list)


class WorkloadExtraction(BaseModel):
    """Structured output wrapper enforced on the LLM response."""

    lines: list[WorkloadLine] = Field(..., min_length=1)


class ParseWorkloadRequest(BaseModel):
    """Plain-English workload description from the user."""

    description: str = Field(..., min_length=5, max_length=2000)


class ParseWorkloadResponse(BaseModel):
    """Structured workload lines returned for user review before calculation."""

    status: Literal["ok", "fallback"]
    lines: list[WorkloadLine] = Field(default_factory=list)
    message: str | None = None
    model_used: str | None = None


class CalculateRequest(BaseModel):
    """Final user-confirmed workload lines for deterministic cost calculation."""

    lines: list[WorkloadLine] = Field(..., min_length=1, max_length=20)


class LeverBreakdown(BaseModel):
    """Non-overlapping dollar savings per optimization lever."""

    downgrade: float
    caching: float
    batch: float
    routing: float
    committed_capacity: float


class ModelOption(BaseModel):
    """Top candidate model option for comparison."""

    provider: str
    model: str
    display_name: str
    quality_tier: QualityTier
    monthly_cost: float
    trade_off: str


class LineCalculationResult(BaseModel):
    """Deterministic cost breakdown for a single workload line."""

    name: str
    current_provider: str
    current_model: str
    current_monthly_cost: float
    recommended_provider: str
    recommended_model: str
    optimized_monthly_cost: float
    monthly_savings: float
    reason: str
    levers: LeverBreakdown
    top_options: list[ModelOption]


class CalculateResponse(BaseModel):
    """Full deterministic cost report."""

    current_monthly_spend: float
    optimized_monthly_spend: float
    monthly_savings: float
    annual_savings: float
    savings_tier: Literal["high_savings", "standard_savings", "already_efficient"]
    meterline_discount_pct: float = 20.0
    lever_totals: LeverBreakdown
    lines: list[LineCalculationResult]


class SaveReportRequest(BaseModel):
    """Post-results lead capture + workload snapshot to save."""

    email: str = Field(..., min_length=5, max_length=254, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    company_name: str | None = Field(default=None, max_length=120)
    role: str | None = Field(default=None, max_length=80)
    spend_band: str | None = Field(default=None, max_length=60)
    lines: list[WorkloadLine] = Field(..., min_length=1, max_length=20)


class SaveReportResponse(BaseModel):
    """Response after saving a report and sending transactional email."""

    report_id: str
    public_url: str
    email_sent: bool
    calculation: CalculateResponse


class PublicReportResponse(BaseModel):
    """Public shareable report with PII (email, company_name) stripped."""

    report_id: str
    created_at: str
    workload_lines: list[WorkloadLine]
    calculation: CalculateResponse
