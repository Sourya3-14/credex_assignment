# Pricing Sources

All prices below are in **USD per 1M tokens** and were verified directly from each provider's official documentation on **2026-12-21**.

---

## OpenAI
- `gpt-6.3-astra` (flagship, <=272K context): input $8.00 / output $40.00 per 1M tokens — https://developers.openai.com/api/docs/pricing — checked 2026-12-21
- `gpt-6.2-sol` (mid-tier, <=272K context): input $2.00 / output $10.00 per 1M tokens — https://developers.openai.com/api/docs/pricing — checked 2026-12-21
- `gpt-6-luna` (smallest, <=272K context): input $0.10 / output $0.50 per 1M tokens — https://developers.openai.com/api/docs/pricing — checked 2026-12-21
- `gpt-4o` (legacy flagship, for baseline migration comparisons): input $2.50 / output $10.00 per 1M tokens — https://developers.openai.com/api/docs/pricing — checked 2026-12-21
- `gpt-4o-mini` (legacy small): input $0.15 / output $0.60 per 1M tokens — https://developers.openai.com/api/docs/pricing — checked 2026-12-21
- Prompt caching (`gpt-6.3-astra` / `gpt-6.2-sol` / `gpt-6-luna`): read $0.40 / $0.10 / $0.01 per 1M tokens (30m write: $10.00 / $2.50 / $0.125; `gpt-4o`: read $1.25; `gpt-4o-mini`: read $0.075) — https://developers.openai.com/api/docs/pricing — checked 2026-12-21
- Batch API: 50% discount on standard input, output, and cached input rates (e.g., `gpt-6.2-sol` batch: $1.00 input / $5.00 output / $0.05 cached) — https://developers.openai.com/api/docs/pricing#batch-pricing-data — checked 2026-12-21

---

## Anthropic
- `claude-opus-5-5` (flagship): input $4.00 / output $20.00 per 1M tokens — https://platform.claude.com/docs/en/about-claude/pricing — checked 2026-12-21
- `claude-sonnet-5-5` (mid-tier): input $2.00 / output $10.00 per 1M tokens — https://platform.claude.com/docs/en/about-claude/pricing — checked 2026-12-21
- `claude-haiku-5-5` (smallest, <=100K prompt tokens): input $0.10 / output $0.50 per 1M tokens (>100K tokens: $0.50 input / $2.50 output) — https://platform.claude.com/docs/en/about-claude/pricing — checked 2026-12-21
- Prompt caching (`claude-opus-5-5`): 5m write $5.00 / 1h write $8.00 / read $0.20 per 1M tokens (0.05x) — https://platform.claude.com/docs/en/about-claude/pricing#prompt-caching — checked 2026-12-21
- Prompt caching (`claude-sonnet-5-5`): 5m write $2.50 / 1h write $4.00 / read $0.10 per 1M tokens (0.05x) — https://platform.claude.com/docs/en/about-claude/pricing#prompt-caching — checked 2026-12-21
- Prompt caching (`claude-haiku-5-5`, <=100K): 5m write $0.125 / 1h write $0.20 / read $0.01 per 1M tokens (0.1x) — https://platform.claude.com/docs/en/about-claude/pricing#prompt-caching — checked 2026-12-21
- Batch API: 50% discount on input and output tokens, stacks with prompt caching (`opus-5-5`: $2.00 / $10.00; `sonnet-5-5`: $1.00 / $5.00; `haiku-5-5`: $0.05 / $0.25) — https://platform.claude.com/docs/en/about-claude/pricing#batch-processing — checked 2026-12-21

---

## Google (Gemini)
- `gemini-4-carbon` (flagship): input $4.00 / output $20.00 per 1M tokens — https://ai.google.dev/gemini-api/docs/pricing#gemini-4-carbon — checked 2026-12-21
- `gemini-3.8-flash` (mid-tier): input $0.75 / output $3.75 per 1M tokens (introductory through 2026-12-31; $1.50 / $7.50 starting 2027-01-01) — https://ai.google.dev/gemini-api/docs/pricing#gemini-3.8-flash — checked 2026-12-21
- `gemini-3.5-flash-lite` (smallest): input $0.30 / output $2.50 per 1M tokens — https://ai.google.dev/gemini-api/docs/pricing — checked 2026-12-21
- Context caching (`gemini-4-carbon` / `gemini-3.8-flash` / `gemini-3.5-flash-lite`): read $0.20 (implicit) / $0.075 (+ $0.50/1M/hr storage through 2026-12-31) / $0.03 per 1M tokens — https://ai.google.dev/gemini-api/docs/pricing — checked 2026-12-21
- Batch API: 50% discount on standard input, output, and cached input rates (`gemini-4-carbon`: $2.00 / $10.00; `gemini-3.8-flash`: $0.375 / $1.875 through 2026-12-31) — https://ai.google.dev/gemini-api/docs/pricing — checked 2026-12-21

---

## Mistral
- `mistral-large-4-0` (flagship): input $0.70 / output $2.10 per 1M tokens — https://docs.mistral.ai/models/mistral-large-4-0 — checked 2026-12-21
- `mistral-small-4-0-26-03` (mid-tier): input $0.15 / output $0.60 per 1M tokens — https://docs.mistral.ai/models/mistral-small-4-0-26-03 — checked 2026-12-21
- `ministral-3-3b-25-12` (smallest): input $0.10 / output $0.10 per 1M tokens — https://docs.mistral.ai/models/ministral-3-3b-25-12 — checked 2026-12-21
- Prompt caching (`mistral-large-4-0`): cached input $0.07 per 1M tokens (0.1x) — https://docs.mistral.ai/models/mistral-large-4-0 — checked 2026-12-21
- Batch API: 50% discount on supported models — https://mistral.ai/pricing — checked 2026-12-21

---

## DeepSeek
> Note: DeepSeek's official API currently lists two active text models (`deepseek-v4-pro` and `deepseek-flash`). Peak hours are 01:00–04:00 and 06:00–10:00 UTC Mon–Fri (excluding Chinese public holidays); all other hours are off-peak (50% cheaper). The cost engine uses **off-peak** as the baseline for batch/async-flexible workloads and **peak** (or blended) as noted.
- `deepseek-v4-pro` (flagship): input $0.66 off-peak ($1.32 peak) / output $1.98 off-peak ($3.96 peak) per 1M tokens — https://api-docs.deepseek.com/quick_start/pricing — checked 2026-12-21
- `deepseek-flash` (mid / small): input $0.15 off-peak ($0.30 peak) / output $0.60 off-peak ($1.20 peak) per 1M tokens — https://api-docs.deepseek.com/quick_start/pricing — checked 2026-12-21
- Prompt caching (`deepseek-v4-pro` / `deepseek-flash`, automatic): cache hit $0.022 / $0.003 off-peak ($0.044 / $0.006 peak) per 1M tokens — https://api-docs.deepseek.com/quick_start/pricing — checked 2026-12-21

---

## Together AI (Hosted Open-Weight Models)
- `meta-muse-spark-open` (Muse Spark Open 816B A42B, flagship): input $1.25 / output $4.25 per 1M tokens — https://www.together.ai/pricing — checked 2026-12-21
- `meta-muse-glimmer` (Muse Glimmer 30B, mid-tier): input $0.35 / output $1.50 per 1M tokens — https://www.together.ai/pricing — checked 2026-12-21
- `qwen3-5-9b` (Qwen3.5 9B, smallest): input $0.17 / output $0.25 per 1M tokens — https://www.together.ai/pricing — checked 2026-12-21
- Prompt caching (`meta-muse-spark-open` / `meta-muse-glimmer`): cached input $0.15 / $0.04 per 1M tokens — https://www.together.ai/pricing — checked 2026-12-21
- Batch API: up to 50% discount off standard serverless rates on eligible models — https://www.together.ai/pricing — checked 2026-12-21
