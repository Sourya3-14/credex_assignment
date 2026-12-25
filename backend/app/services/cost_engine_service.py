from app.models.catalog import ALLOWED_TIERS_BY_REQUIREMENT, MODEL_BY_ID, MODEL_CATALOG, ModelSpec
from app.models.schemas import (
    CalculateResponse,
    LeverBreakdown,
    LineCalculationResult,
    ModelOption,
    WorkloadLine,
)

METERLINE_DISCOUNT = 0.20
ROUTING_EASY_SHARE = 0.30
CACHE_HIT_RATE = 0.95  # 95% cache reads, 5% cache writes when write pricing applies


def _monthly_token_cost(spec: ModelSpec, line: WorkloadLine) -> float:
    input_cost = (line.requests_per_month * line.avg_input_tokens / 1_000_000) * spec.input_per_1m
    output_cost = (line.requests_per_month * line.avg_output_tokens / 1_000_000) * spec.output_per_1m
    return input_cost + output_cost


def _eligible_models(line: WorkloadLine, catalog: list[ModelSpec]) -> list[ModelSpec]:
    allowed = ALLOWED_TIERS_BY_REQUIREMENT[line.quality_requirement]
    candidates = [
        m for m in catalog if m.task_tiers and m.task_tiers[line.task_type] in allowed
    ]
    return sorted(candidates, key=lambda m: _monthly_token_cost(m, line))


def _prompt_caching_savings(spec: ModelSpec, line: WorkloadLine) -> float:
    if spec.cache_read_per_1m is None or line.repeated_prefix_share <= 0:
        return 0.0
    prefix_tokens_m = (
        line.requests_per_month * line.avg_input_tokens * line.repeated_prefix_share
    ) / 1_000_000
    base_cost = prefix_tokens_m * spec.input_per_1m
    write_rate = spec.cache_write_per_1m if spec.cache_write_per_1m is not None else spec.input_per_1m
    cached_cost = prefix_tokens_m * (
        CACHE_HIT_RATE * spec.cache_read_per_1m + (1.0 - CACHE_HIT_RATE) * write_rate
    )
    return max(0.0, base_cost - cached_cost)


def _cheapest_small_model(line: WorkloadLine, catalog: list[ModelSpec]) -> ModelSpec | None:
    small_models = [m for m in catalog if m.tier_class == "small"]
    if not small_models:
        return None
    return min(small_models, key=lambda m: _monthly_token_cost(m, line))


def calculate_line(
    line: WorkloadLine,
    catalog_override: list[ModelSpec] | None = None,
    by_id_override: dict[str, ModelSpec] | None = None,
) -> LineCalculationResult:
    """Apply optimization levers sequentially so savings are never double-counted."""
    catalog = catalog_override or MODEL_CATALOG
    by_id = by_id_override or MODEL_BY_ID
    current_spec = by_id.get(line.model)
    if current_spec is None:
        raise ValueError(f"Unknown model: {line.model}")

    current_cost = _monthly_token_cost(current_spec, line)
    eligible = _eligible_models(line, catalog)
    recommended = eligible[0] if eligible else current_spec

    # Never recommend a more expensive model than the user already runs
    rec_base_cost = _monthly_token_cost(recommended, line)
    if rec_base_cost >= current_cost:
        recommended = current_spec
        rec_base_cost = current_cost

    # 1. Model Downgrade
    downgrade_savings = max(0.0, current_cost - rec_base_cost)
    remaining = rec_base_cost

    # 2. Prompt Caching (computed on the recommended model, never the replaced model)
    caching_savings = min(remaining, _prompt_caching_savings(recommended, line))
    remaining -= caching_savings

    # 3. Batch Pricing (applied to remaining spend after caching)
    batch_savings = 0.0
    if recommended.batch_discount > 0 and line.batch_eligible_share > 0:
        batch_savings = remaining * line.batch_eligible_share * recommended.batch_discount
        remaining -= batch_savings

    # 4. Routing (30% easy requests -> cheapest small model, only if not already small)
    routing_savings = 0.0
    if recommended.tier_class != "small":
        small_model = _cheapest_small_model(line, catalog)
        if small_model is not None:
            small_cost = _monthly_token_cost(small_model, line)
            if small_cost < remaining:
                routing_savings = ROUTING_EASY_SHARE * (remaining - small_cost)
                remaining -= routing_savings

    # 5. Meterline Committed Capacity (flat 20% off remaining spend)
    committed_savings = remaining * METERLINE_DISCOUNT
    optimized_cost = remaining - committed_savings
    total_line_savings = current_cost - optimized_cost

    # Build top 3 options for comparison table
    top_options: list[ModelOption] = []
    for opt in eligible[:3]:
        opt_cost = _monthly_token_cost(opt, line)
        opt_tier = opt.task_tiers[line.task_type] if opt.task_tiers else "strong"
        trade_off = (
            "Lowest cost meeting quality bar"
            if opt.model == recommended.model
            else f"{opt_tier.capitalize()} tier alternative at ${opt.input_per_1m:.2f}/${opt.output_per_1m:.2f} per 1M"
        )
        top_options.append(
            ModelOption(
                provider=opt.provider,
                model=opt.model,
                display_name=opt.display_name,
                quality_tier=opt_tier,
                monthly_cost=round(opt_cost, 2),
                trade_off=trade_off,
            )
        )

    if recommended.model != current_spec.model:
        reason = (
            f"Switch from {current_spec.display_name} to {recommended.display_name} "
            f"for {line.task_type.replace('_', ' ')} ({line.quality_requirement.replace('_', ' ')})."
        )
    else:
        reason = f"Keep {current_spec.display_name} and apply caching, batching, and Meterline capacity."

    return LineCalculationResult(
        name=line.name,
        current_provider=current_spec.provider,
        current_model=current_spec.model,
        current_monthly_cost=round(current_cost, 2),
        recommended_provider=recommended.provider,
        recommended_model=recommended.model,
        optimized_monthly_cost=round(optimized_cost, 2),
        monthly_savings=round(total_line_savings, 2),
        reason=reason,
        levers=LeverBreakdown(
            downgrade=round(downgrade_savings, 2),
            caching=round(caching_savings, 2),
            batch=round(batch_savings, 2),
            routing=round(routing_savings, 2),
            committed_capacity=round(committed_savings, 2),
        ),
        top_options=top_options,
    )


def calculate_workload(
    lines: list[WorkloadLine],
    catalog_override: list[ModelSpec] | None = None,
    by_id_override: dict[str, ModelSpec] | None = None,
) -> CalculateResponse:
    """Calculate deterministic savings across all workload lines."""
    results = [
        calculate_line(line, catalog_override=catalog_override, by_id_override=by_id_override)
        for line in lines
    ]

    current_total = round(sum(r.current_monthly_cost for r in results), 2)
    optimized_total = round(sum(r.optimized_monthly_cost for r in results), 2)
    monthly_savings = round(max(0.0, current_total - optimized_total), 2)
    annual_savings = round(monthly_savings * 12, 2)

    if monthly_savings > 1000.0:
        savings_tier = "high_savings"
    elif monthly_savings < 50.0:
        savings_tier = "already_efficient"
    else:
        savings_tier = "standard_savings"

    lever_totals = LeverBreakdown(
        downgrade=round(sum(r.levers.downgrade for r in results), 2),
        caching=round(sum(r.levers.caching for r in results), 2),
        batch=round(sum(r.levers.batch for r in results), 2),
        routing=round(sum(r.levers.routing for r in results), 2),
        committed_capacity=round(sum(r.levers.committed_capacity for r in results), 2),
    )

    return CalculateResponse(
        current_monthly_spend=current_total,
        optimized_monthly_spend=optimized_total,
        monthly_savings=monthly_savings,
        annual_savings=annual_savings,
        savings_tier=savings_tier,
        lever_totals=lever_totals,
        lines=results,
    )
