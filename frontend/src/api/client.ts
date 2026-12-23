import type {
  CalculateResponse,
  ParseWorkloadResponse,
  PublicReportResponse,
  SaveReportRequest,
  SaveReportResponse,
  WorkloadLine,
} from '../types/api';

const API_BASE = (import.meta.env.VITE_API_URL || 'http://localhost:8000').replace(/\/+$/, '');

export function getApiBaseUrl(): string {
  return API_BASE;
}

export async function parseWorkload(description: string): Promise<ParseWorkloadResponse> {
  try {
    const res = await fetch(`${API_BASE}/api/parse-workload`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ description }),
    });
    const data = await res.json();
    if (!res.ok && data?.status !== 'fallback') {
      return {
        status: 'fallback',
        lines: [],
        message: data?.detail || 'AI intake unavailable. Please use the manual form.',
        model_used: null,
      };
    }
    return data as ParseWorkloadResponse;
  } catch {
    return {
      status: 'fallback',
      lines: [],
      message: 'Could not reach the AI intake service. Please fill out the manual form.',
      model_used: null,
    };
  }
}

export async function calculateCosts(lines: WorkloadLine[]): Promise<CalculateResponse> {
  const res = await fetch(`${API_BASE}/api/calculate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ lines }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err?.detail || 'Failed to calculate costs.');
  }
  return (await res.json()) as CalculateResponse;
}

export async function saveReport(payload: SaveReportRequest): Promise<SaveReportResponse> {
  const res = await fetch(`${API_BASE}/api/reports`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err?.detail || 'Failed to save report.');
  }
  return (await res.json()) as SaveReportResponse;
}

export async function getPublicReport(reportId: string): Promise<PublicReportResponse> {
  const res = await fetch(`${API_BASE}/api/reports/${encodeURIComponent(reportId)}`);
  if (!res.ok) {
    throw new Error(res.status === 404 ? 'Report not found.' : 'Failed to load report.');
  }
  return (await res.json()) as PublicReportResponse;
}
