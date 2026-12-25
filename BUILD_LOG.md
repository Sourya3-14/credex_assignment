# Build Log

## Day 1 — 2026-12-21
**Hours worked:** 5
**Shipped today:** Verified live pricing across 6 providers in `PRICING_SOURCES.md` and task-level quality tiers in `MODEL_TIERS.md`. Finalized `ARCHITECTURE.md` for React (Vite + TypeScript) + FastAPI + Supabase PostgreSQL. Scaffolded the FastAPI MVC backend (`backend/app/`), Pydantic schemas, deterministic sequential cost engine, Gemini plain-English intake with fallback, and 10 unit tests (`pytest`).
**Learned:** Separating the deterministic cost engine from the LLM intake keeps math 100% testable and prevents double-counting across downgrade, caching, batch, routing, and committed-capacity levers. Also confirmed that FastAPI needs to serve SSR `<meta>` tags on `/r/{id}` because social crawlers don't execute client-side React.
**Stuck on:** `pydantic-settings` initially couldn't find `backend/.env` when running commands from the repo root, and `pytest` couldn't resolve `app.*` imports—fixed both with an explicit `Path(__file__).resolve().parent.parent / ".env"` in `config.py` and `pythonpath = .` in `pytest.ini`.
**Tomorrow:** Replace the custom rate limiter with `slowapi`, switch LLM intake to LangChain structured output, and build Supabase persistence, Resend email, and dynamic Open Graph image generation.

## Day 2 — 2026-12-22
**Hours worked:** 5
**Shipped today:** Switched per-IP rate limiting to `slowapi` (`10/hour` on intake, `5/hour` on report saves) and migrated Gemini intake to LangChain (`ChatGoogleGenerativeAI.with_structured_output`). Built `POST /api/reports` with Resend transactional emails, `GET /api/reports/{id}` with PII stripped, SSR Open Graph tags on `/r/{id}`, and a dynamic `1200×630` PNG generator using Pillow on `/api/og/{id}`. Migrated database access from raw `asyncpg` queries to SQLAlchemy 2.0 Async ORM (`ReportRecord`) with connection pooling (`statement_cache_size=0` for Supabase PgBouncer) and auto-schema creation on startup; expanded the test suite to 17 passing tests.
**Learned:** `asyncpg` with Supabase's PgBouncer transaction pooler requires `statement_cache_size=0`, and SQLAlchemy's `Base.metadata.create_all` inside FastAPI's `lifespan` eliminates manual SQL schema scripts while keeping typed ORM safety.
**Stuck on:** Needed to structure the LangChain output as a Pydantic `BaseModel` wrapper (`WorkloadExtraction`) rather than a bare `list[WorkloadLine]` so Gemini's structured output schema validation worked reliably.
**Tomorrow:** Scaffold the React (Vite + TypeScript) + Tailwind + shadcn/ui frontend and wire up the plain-English intake, reviewable workload form, and results view.

## Day 3 — 2026-12-23
**Hours worked:** 4
**Shipped today:** Created `BUILD_LOG.md` for Days 1–2, fixed the LangChain `ChatGoogleGenerativeAI` 8s deadline rejection (`400 INVALID_ARGUMENT`) by enforcing `>= 10s` API deadline, and built the full React + TypeScript + Tailwind CSS frontend (**TokenTrim by Meterline**): plain-English intake, multi-line reviewable workload form with `Inferred` badges, `localStorage` persistence, sequential lever chart, results breakdown with `> $1,000/mo` and `< $50/mo` handling, post-results lead capture, and `/r/:id` public report view. Verified with `tsc && vite build` (`78.08 kB` gzip).
**Learned:** Google's GenAI SDK forwards `timeout` as a server-side deadline header and rejects values under `10s`, unlike `httpx`'s client-only socket timeout. Also confirmed that `npm create vite` without explicit React flags can scaffold a `vanilla-ts` base, so verifying `package.json` and `tsconfig.json` early saves debugging time.
**Stuck on:** `AI intake could not parse your description` was silently swallowed by a broad `except` block until we reproduced the live call and surfaced the `400 INVALID_ARGUMENT` deadline message; added structured warning logs so future fallbacks are immediately diagnosable.
**Tomorrow:** Add GitHub Actions CI (`.github/workflows/ci.yml`), `TESTS.md`, `PROMPTS.md`, and start the entrepreneurial docs (`GTM.md`, `UNIT_ECONOMICS.md`, `LANDING_COPY.md`, `METRICS.md`).

## Day 4 — 2026-12-24
**Hours worked:** 2
**Shipped today:** Reviewed all 6 MVP features against the assignment brief and implemented Bonus 2 (Usage CSV Import): added `csvImport.ts` for browser-side parsing and per-model aggregation of OpenAI/Anthropic usage exports, built `CsvImportCard.tsx` with a one-click sample CSV download, and wired it into `App.tsx`. Verified production build (`tsc && vite build`, `79.90 kB` gzip).
**Learned:** Console CSV exports from OpenAI (`n_context_tokens_total`, `n_generated_tokens_total`) and Anthropic (`input_tokens`, `cache_read_input_tokens`, `output_tokens`) use different header names and dated model IDs, so normalizing headers and mapping model prefixes client-side keeps the import zero-backend and private.
**Stuck on:** Evaluated Bonus 1 (Live spot-check) and confirmed it requires paid keys across multiple providers, so skipped it to stay cost-safe and focused on free, high-value bonus features.
**Tomorrow:** Implement the embeddable `<script>` widget (`widget.js` + `?embed=true`), add GitHub Actions CI (`.github/workflows/ci.yml`), and write the required engineering and entrepreneurial docs (`TESTS.md`, `PROMPTS.md`, `GTM.md`, `UNIT_ECONOMICS.md`).

## Day 5 — 2026-12-25
**Hours worked:** 3
**Shipped today:** Built Bonus 3 (Price-Change Alerts) using OpenRouter's free public Models API (`https://openrouter.ai/api/v1/models`): added `last_price_checked_at` to `ReportRecord`, implemented a daily 00:00 UTC price-diff check with a 10-reports/hour batch sweep (`price_alert_service.py`) and Resend alert emails, plus a protected `POST /api/admin/price-alerts` endpoint. Created `start-app.bat` to launch both FastAPI and Vite together, added a production `backend/Dockerfile` (with `fonts-dejavu-core` for Pillow OG images) and `.dockerignore`, and expanded `pytest` to 20 passing tests.
**Learned:** Re-running every saved report at once does not scale and risks hitting Resend rate limits; checking OpenRouter once at 00:00 UTC and sweeping only 10 oldest-checked reports per hour when a price actually changed keeps DB and CPU load flat.
**Stuck on:** Needed to pass `catalog_override` into `calculate_workload` cleanly so background price checks never mutate the global `MODEL_CATALOG` used by live user requests.
**Tomorrow:** Implement Bonus 4 (embeddable `<script>` widget), add `.github/workflows/ci.yml`, complete `README.md`, `TESTS.md`, `PROMPTS.md`, `RETRO.md`, and the entrepreneurial docs, then deploy live.
