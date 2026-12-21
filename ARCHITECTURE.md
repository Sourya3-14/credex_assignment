# Architecture

## System Diagram

```mermaid
flowchart TD
    U["Visitor (Browser)"] -->|"1. Plain-English or Manual Input"| FE["Next.js App Router (TypeScript + Tailwind + shadcn/ui)"]
    U -->|"2. Persisted in localStorage"| FE

    FE -->|"POST /api/parse-workload"| RL["Rate Limiter & Daily Spend Guard"]
    RL -->|"Within IP & $5/day cap"| LLM["LLM Provider (Structured JSON Output)"]
    RL -->|"Cap hit / timeout / invalid JSON"| FB["Graceful Fallback -> Manual Form"]
    LLM -->|"Validated against Zod schema"| FE

    FE -->|"3. User reviews/edits & submits"| CE["Deterministic Cost Engine (TypeScript)"]
    CE -->|"Pricing & Tiers (JSON/TS tables)"| CE
    CE -->|"4. Instant Results Page"| FE

    FE -->|"POST /api/reports (Optional Email Capture)"| DB["Postgres (Neon / Supabase)"]
    FE -->|"POST /api/reports"| EM["Transactional Email (Resend)"]

    CRAWLER["Social Crawlers (X, LinkedIn, Slack)"] -->|"GET /r/[id]"| SSR["Next.js SSR Report Page"]
    SSR -->|"Reads public fields only"| DB
    SSR -->|"og:image"| OG["Dynamic OG Image Route (/api/og/[id] via next/og)"]
```

---

## Data Flow: Plain-English Input to Final Report

1. **Intake & Persistence (Client):**
   - The visitor lands on the app (no login required) and either types a plain-English description of their workload or fills out the structured workload form directly.
   - All form state is synced to `localStorage` so refreshes never lose user input.
2. **AI Parsing & Validation (Server Route `POST /api/parse-workload`):**
   - Input is checked for max character length (e.g., 2,000 chars), per-IP rate limits, and the global daily LLM spend cap.
   - The server calls a fast, low-cost model with strict JSON/structured output mode and a hard timeout (e.g., 8s).
   - The response is validated in code against a strict **Zod** schema (`provider`, `model`, `requestsPerMonth`, `avgInputTokens`, `avgOutputTokens`, `taskType`, `qualityRequirement`, `repeatedPrefixShare`, `batchEligibleShare`).
   - Any fields not explicitly stated by the user are flagged as `inferred: true`.
   - If the LLM fails, times out, hits the spend cap, or fails Zod validation, the API returns a structured error and the UI falls back to the manual form with a clear message.
3. **Human-in-the-Loop Review (Client):**
   - Extracted workload lines are rendered in the editable form with inferred fields visibly badged. No cost math runs until the user reviews and confirms.
4. **Deterministic Cost Calculation (Pure TypeScript Module):**
   - The cost engine takes the validated workload lines and computes:
     1. Current monthly spend
     2. Model downgrade savings (per task-type quality tier)
     3. Prompt caching savings (applied to the *recommended* model, never double-counted on the replaced model)
     4. Batch pricing savings (on the batch-eligible share)
     5. Routing savings (splitting easy vs. hard requests)
     6. Meterline committed-capacity discount (flat 20% off list price on top)
5. **Results & Shareable Report (`POST /api/reports` & `GET /r/[id]`):**
   - Results render immediately with headline savings, per-line breakdown, top-3 model comparisons, and a lever-contribution chart.
   - Only *after* seeing results can the user optionally enter their email (plus optional company/role/spend band) to save the report and receive a link via Resend.
   - Saving generates a unique public URL (`/r/[id]`). The public route strips email and company name, renders SSR metadata for link previews, and serves a dynamically generated Open Graph image (`/api/og/[id]`) showing the savings figure.

---

## Why This Stack

| Layer | Choice | Why |
| :--- | :--- | :--- |
| **Framework** | **Next.js (App Router, TypeScript)** | Single full-stack TypeScript codebase. Gives us SSR for `/r/[id]` (so X/Slack/LinkedIn crawlers see dynamic meta tags), built-in `next/og` (`ImageResponse`) for dynamic Open Graph savings cards, and serverless API routes so API keys never touch the client bundle. |
| **Styling & UI** | **Tailwind CSS + shadcn/ui** | Fast to build a Product Hunt-grade UI without prebuilt dashboard templates, full control over accessibility (WCAG / Lighthouse >= 90), and minimal bundle size (Lighthouse Performance >= 85). |
| **Validation** | **Zod** | Single source of truth for TypeScript types and runtime validation of LLM JSON outputs, API payloads, and form state. |
| **Database** | **Postgres (Neon or Supabase)** | Reliable, zero-ops free tier, clean schema for saved reports and lead capture, and easy indexing on `id` and `created_at`. |
| **Email** | **Resend** | Simple TypeScript SDK, generous free tier, reliable transactional delivery for saved report links. |
| **Deployment** | **Vercel** | Native support for Next.js App Router, Edge/Serverless functions, and `next/og` with zero cold-start headaches on static/SSR pages. |

### Why not a separate React + FastAPI or Django backend?
- **Only one LLM call exists in the app:** The cost engine is 100% deterministic. We don't need Python's ML/data ecosystem for a single structured-output HTTP call.
- **Dynamic OG images & social crawlers:** A pure client-side React SPA cannot serve dynamic `<meta property="og:image">` tags to social crawlers without an extra SSR/proxy layer. Next.js solves this natively.
- **Operational simplicity:** One repo, one TypeScript type system (`Zod`), one deployment, no CORS configuration, and no sleeping free-tier backend servers hurting Lighthouse or reviewer checks.

---

## Keeping LLM Cost and Latency Bounded

### Cost Safety (Hard Cap <= $5/day)
1. **Cheap, fast model for intake:** Use a small, fast model (e.g., `gpt-4o-mini` or `claude-3-5-haiku` / `gemini-2.5-flash`) with `max_tokens` capped (e.g., 800 tokens). At ~$0.15/1M input tokens, each intake parse costs fractions of a cent.
2. **Input length cap:** Reject plain-English inputs over 2,000 characters on both client and server (`400 Bad Request`).
3. **Per-IP rate limiting:** Limit `POST /api/parse-workload` (e.g., 10 requests/hour/IP) and `POST /api/reports` (e.g., 5 requests/hour/IP) using an in-memory/Redis (Upstash) sliding window.
4. **Hard daily spend cap:** Track daily token/cost usage in Postgres (or Redis) and enforce a hard stop well below $5/day (e.g., $4.50/day soft/hard cutoff), in addition to setting a hard billing limit on the provider dashboard.
5. **What happens when the cap is hit:** The endpoint returns `503 Service Unavailable` with `{ code: "AI_CAP_REACHED" }`. The UI catches this and switches smoothly to the manual workload form with a clear, honest message—keeping the calculator 100% usable.

### Latency Bounds
- **Timeout:** Abort the LLM `fetch` after 8 seconds (`AbortController`) and fall back to the manual form.
- **No LLM on the calculation path:** Cost calculations run synchronously in <5ms in TypeScript.
- **Edge/CDN caching for static pricing & OG images:** Cache generated OG images (`Cache-Control: public, max-age=86400, immutable`) by report ID so repeat social crawls never recompute.

---

## Scaling to 10,000 Reports a Day

At 10,000 reports/day (~0.12 req/sec average, ~2–5 req/sec peak), the architecture holds up well, with a few targeted upgrades:

1. **Distributed Rate Limiting & Spend Counter:** Move from single-instance/DB counters to **Upstash Redis** for atomic `INCR` rate limiting and daily spend tracking across all serverless instances.
2. **Async Email Queue:** Offload Resend email sends to a background queue (e.g., Inngest, QStash, or Trigger.dev) so `POST /api/reports` returns immediately without waiting on third-party SMTP/API latency, with automatic retries on transient failures.
3. **Connection Pooling:** Use Neon/Supabase connection pooling (PgBouncer / HTTP driver) so serverless spikes don't exhaust Postgres connections.
4. **Pre-rendered / CDN-Cached Public Reports:** Cache `GET /r/[id]` and `/api/og/[id]` at the CDN edge (`s-maxage=86400`) since saved reports are immutable snapshots.
5. **LLM Prompt Caching & Multi-Provider Fallback:** Cache the system prompt prefix on the intake model and add an automatic secondary provider fallback if the primary LLM API has elevated latency or 5xx errors.
