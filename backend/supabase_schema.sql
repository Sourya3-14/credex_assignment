-- Run this once in your Supabase SQL Editor
CREATE TABLE IF NOT EXISTS reports (
    id TEXT PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    email TEXT NOT NULL,
    company_name TEXT,
    role TEXT,
    spend_band TEXT,
    current_monthly_spend DOUBLE PRECISION NOT NULL,
    optimized_monthly_spend DOUBLE PRECISION NOT NULL,
    monthly_savings DOUBLE PRECISION NOT NULL,
    annual_savings DOUBLE PRECISION NOT NULL,
    savings_tier TEXT NOT NULL,
    workload_lines JSONB NOT NULL,
    calculation_result JSONB NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_reports_created_at ON reports (created_at DESC);
