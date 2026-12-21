import pytest

from app.models.schemas import WorkloadLine
from app.services.cost_engine_service import calculate_line, calculate_workload


def _sample_line(**overrides) -> WorkloadLine:
    defaults = {
        "name": "Support Bot",
        "provider": "openai",
        "model": "gpt-6.3-astra",
        "requests_per_month": 40_000,
        "avg_input_tokens": 1500,
        "avg_output_tokens": 500,
        "task_type": "chat",
        "quality_requirement": "good_enough",
        "repeated_prefix_share": 0.50,
        "batch_eligible_share": 0.20,
    }
    defaults.update(overrides)
    return WorkloadLine(**defaults)


def test_baseline_current_cost_math():
    line = _sample_line()
    result = calculate_line(line)
    # 40k * 1500 = 60M input @ $8/1M = $480; 40k * 500 = 20M output @ $40/1M = $800 => $1,280
    assert result.current_monthly_cost == 1280.00


def test_no_double_counting_invariant():
    line = _sample_line()
    result = calculate_line(line)
    total_levers = (
        result.levers.downgrade
        + result.levers.caching
        + result.levers.batch
        + result.levers.routing
        + result.levers.committed_capacity
    )
    assert abs((result.current_monthly_cost - total_levers) - result.optimized_monthly_cost) <= 0.05
    assert result.monthly_savings <= result.current_monthly_cost


def test_must_stay_frontier_blocks_small_downgrade():
    line = _sample_line(task_type="agentic_multi_step", quality_requirement="must_stay_frontier")
    result = calculate_line(line)
    assert result.recommended_model in {"gpt-6.3-astra", "claude-opus-5-5", "gemini-4-carbon"}


def test_already_efficient_under_50_savings():
    line = _sample_line(
        provider="mistral",
        model="ministral-3-3b-25-12",
        requests_per_month=1_000,
        avg_input_tokens=500,
        avg_output_tokens=200,
        task_type="classification_extraction",
        quality_requirement="cheapest_that_works",
        repeated_prefix_share=0.0,
        batch_eligible_share=0.0,
    )
    report = calculate_workload([line])
    assert report.savings_tier == "already_efficient"
    assert report.monthly_savings < 50.0


def test_high_savings_over_1000():
    line = _sample_line(requests_per_month=100_000)
    report = calculate_workload([line])
    assert report.savings_tier == "high_savings"
    assert report.monthly_savings > 1000.0
    assert report.annual_savings == round(report.monthly_savings * 12, 2)


def test_unknown_model_raises_value_error():
    line = _sample_line(model="non-existent-model-99")
    with pytest.raises(ValueError, match="Unknown model"):
        calculate_line(line)
