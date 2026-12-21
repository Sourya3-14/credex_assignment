from dataclasses import dataclass
from app.models.schemas import QualityRequirement, QualityTier, TaskType


@dataclass(frozen=True)
class ModelSpec:
    """Pricing and quality metadata traced to PRICING_SOURCES.md and MODEL_TIERS.md."""

    provider: str
    model: str
    display_name: str
    tier_class: str  # flagship | mid | small | legacy
    input_per_1m: float
    output_per_1m: float
    cache_read_per_1m: float | None = None
    cache_write_per_1m: float | None = None
    batch_discount: float = 0.0  # e.g., 0.50 = 50% off
    task_tiers: dict[TaskType, QualityTier] | None = None


def _tiers(
    chat: QualityTier,
    extraction: QualityTier,
    summary: QualityTier,
    code: QualityTier,
    rag: QualityTier,
    agentic: QualityTier,
) -> dict[TaskType, QualityTier]:
    return {
        "chat": chat,
        "classification_extraction": extraction,
        "summarisation": summary,
        "code_generation": code,
        "rag_qa": rag,
        "agentic_multi_step": agentic,
    }


MODEL_CATALOG: list[ModelSpec] = [
    # --- OpenAI ---
    ModelSpec(
        provider="openai",
        model="gpt-6.3-astra",
        display_name="GPT-6.3 Astra",
        tier_class="flagship",
        input_per_1m=8.00,
        output_per_1m=40.00,
        cache_read_per_1m=0.40,
        cache_write_per_1m=10.00,
        batch_discount=0.50,
        task_tiers=_tiers("frontier", "frontier", "frontier", "frontier", "frontier", "frontier"),
    ),
    ModelSpec(
        provider="openai",
        model="gpt-6.2-sol",
        display_name="GPT-6.2 Sol",
        tier_class="mid",
        input_per_1m=2.00,
        output_per_1m=10.00,
        cache_read_per_1m=0.10,
        cache_write_per_1m=2.50,
        batch_discount=0.50,
        task_tiers=_tiers("strong", "strong", "strong", "strong", "strong", "strong"),
    ),
    ModelSpec(
        provider="openai",
        model="gpt-6-luna",
        display_name="GPT-6 Luna",
        tier_class="small",
        input_per_1m=0.10,
        output_per_1m=0.50,
        cache_read_per_1m=0.01,
        cache_write_per_1m=0.125,
        batch_discount=0.50,
        task_tiers=_tiers("basic", "strong", "strong", "basic", "basic", "basic"),
    ),
    ModelSpec(
        provider="openai",
        model="gpt-4o",
        display_name="GPT-4o (Legacy)",
        tier_class="legacy",
        input_per_1m=2.50,
        output_per_1m=10.00,
        cache_read_per_1m=1.25,
        batch_discount=0.50,
        task_tiers=_tiers("strong", "strong", "strong", "strong", "strong", "basic"),
    ),
    ModelSpec(
        provider="openai",
        model="gpt-4o-mini",
        display_name="GPT-4o mini (Legacy)",
        tier_class="legacy",
        input_per_1m=0.15,
        output_per_1m=0.60,
        cache_read_per_1m=0.075,
        batch_discount=0.50,
        task_tiers=_tiers("basic", "strong", "basic", "basic", "basic", "basic"),
    ),
    # --- Anthropic ---
    ModelSpec(
        provider="anthropic",
        model="claude-opus-5-5",
        display_name="Claude Opus 5.5",
        tier_class="flagship",
        input_per_1m=4.00,
        output_per_1m=20.00,
        cache_read_per_1m=0.20,
        cache_write_per_1m=5.00,
        batch_discount=0.50,
        task_tiers=_tiers("frontier", "frontier", "frontier", "frontier", "frontier", "frontier"),
    ),
    ModelSpec(
        provider="anthropic",
        model="claude-sonnet-5-5",
        display_name="Claude Sonnet 5.5",
        tier_class="mid",
        input_per_1m=2.00,
        output_per_1m=10.00,
        cache_read_per_1m=0.10,
        cache_write_per_1m=2.50,
        batch_discount=0.50,
        task_tiers=_tiers("strong", "strong", "strong", "strong", "strong", "strong"),
    ),
    ModelSpec(
        provider="anthropic",
        model="claude-haiku-5-5",
        display_name="Claude Haiku 5.5",
        tier_class="small",
        input_per_1m=0.10,
        output_per_1m=0.50,
        cache_read_per_1m=0.01,
        cache_write_per_1m=0.125,
        batch_discount=0.50,
        task_tiers=_tiers("basic", "strong", "strong", "basic", "basic", "basic"),
    ),
    # --- Google (Gemini) ---
    ModelSpec(
        provider="google",
        model="gemini-4-carbon",
        display_name="Gemini 4 Carbon",
        tier_class="flagship",
        input_per_1m=4.00,
        output_per_1m=20.00,
        cache_read_per_1m=0.20,
        batch_discount=0.50,
        task_tiers=_tiers("frontier", "frontier", "frontier", "frontier", "frontier", "frontier"),
    ),
    ModelSpec(
        provider="google",
        model="gemini-3.8-flash",
        display_name="Gemini 3.8 Flash",
        tier_class="mid",
        input_per_1m=0.75,
        output_per_1m=3.75,
        cache_read_per_1m=0.075,
        batch_discount=0.50,
        task_tiers=_tiers("strong", "strong", "strong", "strong", "strong", "strong"),
    ),
    ModelSpec(
        provider="google",
        model="gemini-3.5-flash-lite",
        display_name="Gemini 3.5 Flash-Lite",
        tier_class="small",
        input_per_1m=0.30,
        output_per_1m=2.50,
        cache_read_per_1m=0.03,
        batch_discount=0.50,
        task_tiers=_tiers("basic", "strong", "basic", "basic", "basic", "basic"),
    ),
    # --- Mistral ---
    ModelSpec(
        provider="mistral",
        model="mistral-large-4-0",
        display_name="Mistral Large 4",
        tier_class="flagship",
        input_per_1m=0.70,
        output_per_1m=2.10,
        cache_read_per_1m=0.07,
        batch_discount=0.50,
        task_tiers=_tiers("strong", "strong", "strong", "frontier", "strong", "strong"),
    ),
    ModelSpec(
        provider="mistral",
        model="mistral-small-4-0-26-03",
        display_name="Mistral Small 4",
        tier_class="mid",
        input_per_1m=0.15,
        output_per_1m=0.60,
        batch_discount=0.50,
        task_tiers=_tiers("basic", "strong", "strong", "basic", "strong", "basic"),
    ),
    ModelSpec(
        provider="mistral",
        model="ministral-3-3b-25-12",
        display_name="Ministral 3 3B",
        tier_class="small",
        input_per_1m=0.10,
        output_per_1m=0.10,
        batch_discount=0.0,
        task_tiers=_tiers("basic", "basic", "basic", "basic", "basic", "basic"),
    ),
    # --- DeepSeek ---
    ModelSpec(
        provider="deepseek",
        model="deepseek-v4-pro",
        display_name="DeepSeek-V4-Pro",
        tier_class="flagship",
        input_per_1m=0.66,
        output_per_1m=1.98,
        cache_read_per_1m=0.022,
        batch_discount=0.0,
        task_tiers=_tiers("strong", "strong", "strong", "strong", "strong", "strong"),
    ),
    ModelSpec(
        provider="deepseek",
        model="deepseek-flash",
        display_name="DeepSeek-V4.1-Flash",
        tier_class="small",
        input_per_1m=0.15,
        output_per_1m=0.60,
        cache_read_per_1m=0.003,
        batch_discount=0.0,
        task_tiers=_tiers("basic", "strong", "strong", "basic", "strong", "basic"),
    ),
    # --- Together AI (Hosted Open-Weight) ---
    ModelSpec(
        provider="together",
        model="meta-muse-spark-open",
        display_name="Muse Spark Open 816B",
        tier_class="flagship",
        input_per_1m=1.25,
        output_per_1m=4.25,
        cache_read_per_1m=0.15,
        batch_discount=0.50,
        task_tiers=_tiers("frontier", "strong", "strong", "strong", "strong", "strong"),
    ),
    ModelSpec(
        provider="together",
        model="meta-muse-glimmer",
        display_name="Muse Glimmer 30B",
        tier_class="mid",
        input_per_1m=0.35,
        output_per_1m=1.50,
        cache_read_per_1m=0.04,
        batch_discount=0.50,
        task_tiers=_tiers("basic", "strong", "basic", "basic", "basic", "basic"),
    ),
    ModelSpec(
        provider="together",
        model="qwen3-5-9b",
        display_name="Qwen3.5 9B",
        tier_class="small",
        input_per_1m=0.17,
        output_per_1m=0.25,
        batch_discount=0.50,
        task_tiers=_tiers("basic", "strong", "basic", "basic", "basic", "basic"),
    ),
]

MODEL_BY_ID: dict[str, ModelSpec] = {m.model: m for m in MODEL_CATALOG}

ALLOWED_TIERS_BY_REQUIREMENT: dict[QualityRequirement, set[QualityTier]] = {
    "must_stay_frontier": {"frontier"},
    "good_enough": {"frontier", "strong"},
    "cheapest_that_works": {"frontier", "strong", "basic"},
}
