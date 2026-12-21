# Architecture

## System Diagram

```mermaid
flowchart TD
    U["Visitor (Browser)"] -->|"1. Plain-English or Manual Input"| FE["React + TypeScript SPA (Vite + Tailwind + shadcn/ui)"]
    U -->|"2. Persisted in localStorage"| FE

    FE -->|"POST /api/parse-workload"| API["FastAPI Backend (Python + Pydantic v2)"]
    API -->|"Rate Limit & $5/day Spend Guard"| LLM["LLM Provider (Structured JSON Output)"]
    LLM -->|"Validated via Pydantic schema"| FE
    API -->|"Cap hit / timeout / invalid JSON"| FB["Graceful Fallback -> Manual Form"]

    FE -->|"3. User reviews/edits & submits"| API
    API -->|"4. Deterministic Cost Engine (Python)"| CE["Pricing & Tier Tables"]
    CE -->|"Returns breakdown + top 3 models"| FE

    FE -->|"POST /api/reports (Optional Email Capture)"| API
    API -->|"Stores lead & report"| DB["Supabase PostgreSQL"]
    API -->|"Sends report link"| EM["Resend (Transactional Email)"]

    CRAWLER["Social Crawlers (X, LinkedIn, Slack)"] -->|"GET /r/{id}"| API
    API -->|"Reads public fields only (no email/company)"| DB
    API -->|"og:image -> GET /api/og/{id}"| OG["Dynamic OG Image Generator (Pillow 1200x630 PNG)"]
```

---

## Data Flow: Plain-English Input to Final Report

1. **Intake & Persistence (React Client):**
   - The visitor lands on the app (no login required) and either types a plain-English workload description or fills out the structured workload form directly.
   - All form state is synced to `localStorage` so page reloads never lose user input.
2. **AI Parsing & Validation (`POST /api/parse-workload` on FastAPI):**
   - FastAPI enforces a maximum input length (e.g., 2,000 characters), per-IP rate limiting, and the global daily LLM spend cap.
   - The server calls a fast, low-cost model with structured JSON output and a hard 8-second timeout.
   - The response is validated against a strict **Pydantic v2** schema (`provider`, `model`, `requests_per_month`, `avg_input_tokens`, `avg_output_tokens`, `task_type`, `quality_requirement`, `repeated_prefix_share`, `batch_eligible_share`).
   - Any fields not explicitly stated by the user are flagged as `inferred: true`.
   - If the LLM fails, times out, hits the spend cap, or fails Pydantic validation, FastAPI returns a structured error and the React UI falls back to the manual form with a clear message.
3. **Human-in-the-Loop Review (React Client):**
   - Extracted workload lines populate the editable form with inferred fields visibly badged. No cost math runs until the user reviews and confirms.
4. **Deterministic Cost Calculation (`POST /api/calculate` on FastAPI):**
   - The Python cost engine runs deterministically (zero LLM involvement) using the verified tables from `PRICING_SOURCES.md` and `MODEL_TIERS.md`:
     1. Current monthly spend
     2. Model downgrade savings (per task-type quality tier)
     3. Prompt caching savings (applied to the *recommended* model, never double-counted on the replaced model)
     4. Batch pricing savings (on the batch-eligible share)
     5. Routing savings (splitting easy vs. hard requests)
     6. Meterline committed-capacity discount (flat 20% off list price on top)
5. **Results, Lead Capture & Shareable Report (`POST /api/reports`, `GET /r/{id}`, `GET /api/og/{id}`):**
   - Results render immediately with headline savings, per-line breakdown, top-3 model comparisons, and a lever-contribution chart.
   - Only *after* seeing results can the user optionally enter their email (plus optional company name, role, and spend band) to save the report and receive a link via Resend.
   - **Social Crawlers & Public URLs:** Because a pure React SPA does not execute JavaScript for social crawlers (X, LinkedIn, Slack), `GET /r/{id}` is served by FastAPI with server-rendered `<meta property="og:...">` and `twitter:card` tags containing the dynamic savings figure (with email and company name stripped), and points `og:image` to `GET /api/og/{id}`, which renders a `1200×630` PNG card via **Pillow**. Human visitors on `/r/{id}` load the React results view cleanly.

---

## Why This Stack

| Layer | Choice | Why |
| :--- | :--- | :--- |
| **Frontend** | **React (Vite) + TypeScript + Tailwind CSS + shadcn/ui** | TypeScript catches schema and API contract bugs early. Vite keeps the client bundle lean for Lighthouse (`Performance >= 85`, `Accessibility >= 90`, `Best Practices >= 90`), while Tailwind + shadcn/ui gives full UI/accessibility control without prebuilt dashboard templates. |
| **Backend** | **FastAPI (Python 3.12+ + Pydantic v2)** | Native `async`/`await` for non-blocking LLM and Resend HTTP calls, automatic OpenAPI docs, and Pydantic v2 validation that maps 1-to-1 to the LLM's structured JSON schema. Keeping the cost engine in Python also prevents client-side tampering with saved report math and unifies all engine + LLM tests under `pytest`. |
| **Database** | **Supabase PostgreSQL** | Managed Postgres with reliable free-tier hosting, clean relational schema for reports and leads, and straightforward SQL/connection-pool support from FastAPI. |
| **Email** | **Resend** | Simple REST/SDK integration from FastAPI with a generous free tier for transactional report links. |
| **OG Image Generation** | **Pillow (`PIL`)** | Lightweight, zero-browser dependency in Python for rendering crisp `1200×630` Open Graph PNG cards on `/api/og/{id}`. |
| **Deployment** | **Vercel / Cloudflare Pages (React) + Fly.io / Render (FastAPI)** | Static/CDN edge delivery for the React frontend and dedicated container hosting for FastAPI with strict CORS allowlisting. |

---

## Keeping LLM Cost and Latency Bounded

### Cost Safety (Hard Cap <= $5/day)
1. **Low-cost intake model:** Use a fast, inexpensive model (e.g., `gpt-4o-mini` / `gemini-3.5-flash-lite` / `claude-haiku-5-5`) with `max_tokens` capped at 800 tokens.
2. **Input length limit:** Reject plain-English inputs over 2,000 characters on both the React client and FastAPI (`400 Bad Request`).
3. **Per-IP rate limiting:** Enforce sliding-window rate limits (e.g., 10 requests/hour/IP on `/api/parse-workload`, 5 requests/hour/IP on `/api/reports`) via FastAPI middleware/dependencies.
4. **Hard daily spend cap:** Track daily token/cost usage in Supabase Postgres (or Redis) and enforce a hard cutoff at **$4.50/day** (safely under the $5/day limit), paired with a hard billing cap on the LLM provider dashboard.
5. **Cap-hit behavior:** When the daily cap is reached, `/api/parse-workload` returns `503 Service Unavailable` (`code: "AI_CAP_REACHED"`). The React frontend catches this and switches smoothly to the manual workload form with a clear message—keeping the calculator 100% functional.

### Latency Bounds
- **Timeout:** Enforce an 8-second `httpx` timeout on the LLM call; on timeout, fall back to the manual form.
- **Zero-LLM calculation path:** The deterministic cost engine runs in <5ms in Python.
- **Cached OG images:** Return `Cache-Control: public, max-age=86400, immutable` on `/api/og/{id}` so repeat crawler hits are served from CDN/browser cache without re-rendering.

---

## Scaling to 10,000 Reports a Day

At 10,000 reports/day (~0.12 req/sec average, ~2–5 req/sec peak), the architecture scales with targeted upgrades:

1. **Redis for Rate Limiting & Spend Tracking:** Move per-IP rate limiting and the daily spend counter from in-process/Postgres to **Redis (Upstash)** for atomic `INCR` operations across multiple FastAPI replicas.
2. **Background Worker for Emails:** Offload Resend email delivery to a background task queue (e.g., ARQ/Celery with Redis) so `POST /api/reports` responds immediately with automatic retries on transient email API errors.
3. **Supabase Connection Pooling (PgBouncer):** Route FastAPI database connections through Supabase's transaction pooler (`port 6543`) so concurrent async workers never exhaust Postgres connections.
4. **CDN Caching for Public Reports & OG Images:** Place Cloudflare in front of `/r/{id}` and `/api/og/{id}` with `s-maxage=86400` since saved report snapshots are immutable.
5. **Multi-Provider LLM Fallback:** Add an automatic secondary provider fallback for `/api/parse-workload` in case the primary LLM API experiences elevated latency or 5xx outages.
