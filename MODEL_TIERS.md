# Model Quality Tiers

This document defines how models from [PRICING_SOURCES.md](./PRICING_SOURCES.md) are grouped into **quality tiers per task type** for the deterministic cost engine.

## How Quality Requirements Map to Tiers

| User Quality Requirement | Eligible Model Tiers |
| :--- | :--- |
| **Must stay frontier** (`must_stay_frontier`) | `Frontier` only |
| **Good enough is fine** (`good_enough`) | `Frontier`, `Strong` |
| **Cheapest that works** (`cheapest_that_works`) | `Frontier`, `Strong`, `Basic` |

> **Core principle:** A small model can be `Strong` for **Classification / Extraction** (where structured output and instruction-following dominate) while remaining `Basic` for **Agentic / Multi-step** or **Code Generation** (where long-horizon planning and tool-use error compounding matter).

---

## Tier Placements by Task Type

### 1. Chat (General Conversational Assistant)
| Tier | Models | Primary Evidence & Source |
| :--- | :--- | :--- |
| **Frontier** | `gpt-6.3-astra`, `claude-opus-5-5`, `gemini-4-carbon`, `meta-muse-spark-open` | Top cluster on Artificial Analysis Intelligence Index (scores ~55–62) and LMArena general chat preference — [Artificial Analysis](https://artificialanalysis.ai/leaderboards/models), [LMArena](https://lmarena.ai/) |
| **Strong** | `gpt-6.2-sol`, `claude-sonnet-5-5`, `gemini-3.8-flash`, `mistral-large-4-0`, `deepseek-v4-pro`, `gpt-4o` | High conversational quality at mid-tier pricing (`gpt-6.2-sol` scores 57 and `claude-sonnet-5-5` scores 55 on Artificial Analysis) — [Artificial Analysis](https://artificialanalysis.ai/leaderboards/models), [Mistral Large 4 Docs](https://docs.mistral.ai/models/mistral-large-4-0) |
| **Basic** | `gpt-6-luna`, `claude-haiku-5-5`, `gemini-3.5-flash-lite`, `mistral-small-4-0-26-03`, `ministral-3-3b-25-12`, `deepseek-flash`, `meta-muse-glimmer`, `qwen3-5-9b`, `gpt-4o-mini` | Fast, low-latency models suited for routine Q&A and scripted chat — [OpenAI Models](https://developers.openai.com/api/docs/models), [Anthropic Models](https://platform.claude.com/docs/en/about-claude/models/overview), [Gemini Models](https://ai.google.dev/gemini-api/docs/models) |

---

### 2. Classification / Extraction (Tagging, Routing, Structured JSON)
| Tier | Models | Primary Evidence & Source |
| :--- | :--- | :--- |
| **Frontier** | `gpt-6.3-astra`, `claude-opus-5-5`, `gemini-4-carbon` | Overkill for most extraction, included for users requiring zero-compromise edge-case accuracy — [OpenAI Models](https://developers.openai.com/api/docs/models), [Gemini Pricing](https://ai.google.dev/gemini-api/docs/pricing) |
| **Strong** | `gpt-6.2-sol`, `gpt-6-luna`, `claude-sonnet-5-5`, `claude-haiku-5-5`, `gemini-3.8-flash`, `gemini-3.5-flash-lite`, `mistral-large-4-0`, `mistral-small-4-0-26-03`, `deepseek-v4-pro`, `deepseek-flash`, `meta-muse-spark-open`, `meta-muse-glimmer`, `qwen3-5-9b`, `gpt-4o`, `gpt-4o-mini` | Native structured JSON output and function calling supported across all listed models; small/flash models achieve high schema adherence at 10–40× lower cost — [Mistral Small 4 Docs](https://docs.mistral.ai/models/mistral-small-4-0-26-03), [DeepSeek API Docs](https://api-docs.deepseek.com/quick_start/pricing), [Together AI Models](https://www.together.ai/models/qwen3-5-9b) |
| **Basic** | `ministral-3-3b-25-12` | Compact 3B edge model; reliable for simple binary/multi-class tagging, less reliable on deeply nested schemas — [Ministral 3 3B Docs](https://docs.mistral.ai/models/ministral-3-3b-25-12) |

---

### 3. Summarisation (Docs, Transcripts, Digests)
| Tier | Models | Primary Evidence & Source |
| :--- | :--- | :--- |
| **Frontier** | `gpt-6.3-astra`, `claude-opus-5-5`, `gemini-4-carbon` | Best nuance retention on dense legal/medical/technical synthesis — [Claude Pricing & Models](https://platform.claude.com/docs/en/about-claude/pricing), [Gemini Carbon Docs](https://ai.google.dev/gemini-api/docs/pricing#gemini-4-carbon) |
| **Strong** | `gpt-6.2-sol`, `gpt-6-luna`, `claude-sonnet-5-5`, `claude-haiku-5-5`, `gemini-3.8-flash`, `mistral-large-4-0`, `mistral-small-4-0-26-03`, `deepseek-v4-pro`, `deepseek-flash`, `meta-muse-spark-open`, `gpt-4o` | 256K–1M context windows (`deepseek-flash` 1M, `mistral-small-4` 256K, `gemini-3.8-flash` 1M, `claude-haiku-5-5` 1M) handle long-document digests cleanly — [DeepSeek Docs](https://api-docs.deepseek.com/quick_start/pricing), [Gemini 3.8 Flash](https://ai.google.dev/gemini-api/docs/pricing#gemini-3.8-flash) |
| **Basic** | `gemini-3.5-flash-lite`, `ministral-3-3b-25-12`, `meta-muse-glimmer`, `qwen3-5-9b`, `gpt-4o-mini` | Fast, economical for short-to-medium summaries and bullet extraction — [Together AI Pricing](https://www.together.ai/pricing), [OpenAI Pricing](https://developers.openai.com/api/docs/pricing) |

---

### 4. Code Generation (Autocomplete, Refactoring, Bug Fixing)
| Tier | Models | Primary Evidence & Source |
| :--- | :--- | :--- |
| **Frontier** | `gpt-6.3-astra`, `claude-opus-5-5`, `gemini-4-carbon`, `mistral-large-4-0` | Top tier on SWE-Bench, FrontierCode 2.0, and cybersecurity/code-patching benchmarks (`mistral-large-4-0` leads open-weight SciCode-Verified & FrontierCode 2.0) — [SWE-bench](https://www.swebench.com/), [Mistral Large 4 Docs](https://docs.mistral.ai/models/mistral-large-4-0) |
| **Strong** | `gpt-6.2-sol`, `claude-sonnet-5-5`, `gemini-3.8-flash`, `deepseek-v4-pro`, `meta-muse-spark-open`, `gpt-4o` | `claude-sonnet-5-5` scores 81.3% on SWE-Bench Pro and 70.6% on Terminal-Bench 4.0; `gemini-3.8-flash` reaches ~73.7% on DeepSWE v1.1 — [Artificial Analysis](https://artificialanalysis.ai/leaderboards/models), [Gemini 3.8 Flash](https://ai.google.dev/gemini-api/docs/pricing#gemini-3.8-flash) |
| **Basic** | `gpt-6-luna`, `claude-haiku-5-5`, `gemini-3.5-flash-lite`, `mistral-small-4-0-26-03`, `ministral-3-3b-25-12`, `deepseek-flash`, `meta-muse-glimmer`, `qwen3-5-9b`, `gpt-4o-mini` | `claude-haiku-5-5` (46.4% FrontierCode) and `gpt-6-luna` (42.4% FrontierCode) work well for single-file snippets and boilerplate, not repo-wide refactors — [Anthropic Models](https://platform.claude.com/docs/en/about-claude/models/overview), [Together AI Qwen3.5 9B](https://www.together.ai/models/qwen3-5-9b) |

---

### 5. RAG / Q&A (Grounded Retrieval & Citation)
| Tier | Models | Primary Evidence & Source |
| :--- | :--- | :--- |
| **Frontier** | `gpt-6.3-astra`, `claude-opus-5-5`, `gemini-4-carbon` | Highest factual adherence and lowest hallucination rates on long-context grounded prompts — [Gemini Carbon Docs](https://ai.google.dev/gemini-api/docs/pricing#gemini-4-carbon), [Anthropic Pricing](https://platform.claude.com/docs/en/about-claude/pricing) |
| **Strong** | `gpt-6.2-sol`, `claude-sonnet-5-5`, `gemini-3.8-flash`, `mistral-large-4-0`, `mistral-small-4-0-26-03`, `deepseek-v4-pro`, `deepseek-flash`, `meta-muse-spark-open`, `gpt-4o` | 256K–1M context windows plus cheap prompt/context caching make grounded Q&A highly accurate at mid/low cost — [DeepSeek Docs](https://api-docs.deepseek.com/quick_start/pricing), [Mistral Small 4 Docs](https://docs.mistral.ai/models/mistral-small-4-0-26-03) |
| **Basic** | `gpt-6-luna`, `claude-haiku-5-5`, `gemini-3.5-flash-lite`, `ministral-3-3b-25-12`, `meta-muse-glimmer`, `qwen3-5-9b`, `gpt-4o-mini` | Effective when retrieved chunks are short and tightly scoped; higher risk of missing subtle cross-chunk contradictions — [OpenAI Pricing](https://developers.openai.com/api/docs/pricing) |

---

### 6. Agentic / Multi-Step (Tool Calling, Planning, Computer Use)
| Tier | Models | Primary Evidence & Source |
| :--- | :--- | :--- |
| **Frontier** | `gpt-6.3-astra`, `claude-opus-5-5`, `gemini-4-carbon` | Built specifically for autonomous multi-step agents and long-horizon tool loops with low error compounding — [Gemini Carbon Docs](https://ai.google.dev/gemini-api/docs/pricing#gemini-4-carbon), [Artificial Analysis](https://artificialanalysis.ai/leaderboards/models) |
| **Strong** | `gpt-6.2-sol`, `claude-sonnet-5-5`, `gemini-3.8-flash`, `mistral-large-4-0`, `deepseek-v4-pro`, `meta-muse-spark-open` | Strong tool-use reliability (`claude-sonnet-5-5`: 70.6% Terminal-Bench 4.0; `gemini-3.8-flash`: engineered for autonomous agents) — [Anthropic Models](https://platform.claude.com/docs/en/about-claude/models/overview), [Gemini 3.8 Flash](https://ai.google.dev/gemini-api/docs/pricing#gemini-3.8-flash) |
| **Basic** | `gpt-6-luna`, `claude-haiku-5-5`, `gemini-3.5-flash-lite`, `mistral-small-4-0-26-03`, `ministral-3-3b-25-12`, `deepseek-flash`, `meta-muse-glimmer`, `qwen3-5-9b`, `gpt-4o`, `gpt-4o-mini` | Best used as **routed subagents** rather than primary orchestrators (`claude-haiku-5-5` hits 72.4% on OSWorld 2.1 vs. `gpt-6-luna` at 48.9%, but Terminal-Bench 4.0 drops to 39.2% / 16.4%) — [Anthropic Models](https://platform.claude.com/docs/en/about-claude/models/overview), [OpenAI Models](https://developers.openai.com/api/docs/models) |

---

## Where Judgment Was Used

Public benchmarks heavily over-index on **coding** (SWE-bench, Terminal-Bench) and **math/reasoning**, leaving gaps for everyday production tasks like classification, summarisation, and RAG. I applied explicit judgment in four areas:

1. **Promoting small models to `Strong` for Classification/Extraction and Summarisation:**
   Benchmarks rarely isolate "tag 200k support tickets into 8 categories." Because `gpt-6-luna`, `claude-haiku-5-5`, `deepseek-flash`, and `qwen3-5-9b` all support strict JSON/structured outputs and score well above legacy `gpt-4o-mini` on instruction following, I placed them in `Strong` for extraction/summarisation so `"good enough is fine"` unlocks real downgrades instead of needlessly keeping users on mid-tier $2/1M models.
2. **Keeping `Basic` models out of `Strong` for Agentic / Multi-Step:**
   In multi-step agent loops, a 5% per-step tool-calling error compounds across 10 steps into a ~40% task failure rate. Even though `claude-haiku-5-5` performs well on single-turn computer use (OSWorld 2.1), its Terminal-Bench 4.0 drop (39.2% vs. Sonnet 5.5's 70.6%) led me to keep all small/mini models in `Basic` for agentic workloads.
3. **Treating `gpt-4o` as `Strong` (not `Frontier`) in late 2026:**
   Users still running legacy `gpt-4o` ($2.50/$10.00) often assume they are on a frontier model. Current-gen `gpt-6.2-sol` ($2.00/$10.00) and `gemini-3.8-flash` ($0.75/$3.75) outperform `gpt-4o` at lower cost, so `gpt-4o` is placed in `Strong` (and `Basic` for agentic) to surface safe upgrades/savings.
4. **Conservative placement of newly released open-weight models (`meta-muse-glimmer`, `qwen3-5-9b`):**
   Where independent leaderboard coverage for specific task slices (like long-context RAG) is still sparse, I placed them one tier lower (`Basic` for RAG and Agentic) rather than over-promising quality to a user's production workload.
