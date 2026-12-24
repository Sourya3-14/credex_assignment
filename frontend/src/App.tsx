import { useEffect, useState } from 'react';
import { ArrowLeft, Zap } from 'lucide-react';
import { calculateCosts, getPublicReport, parseWorkload } from './api/client';
import { CsvImportCard } from './components/CsvImportCard';
import { PlainEnglishIntake } from './components/PlainEnglishIntake';
import { ResultsView } from './components/ResultsView';
import { WorkloadForm } from './components/WorkloadForm';
import { createEmptyWorkloadLine } from './data/models';
import type { CalculateResponse, PublicReportResponse, WorkloadLine } from './types/api';

const STORAGE_KEY_LINES = 'tokentrim_workload_lines_v1';
const STORAGE_KEY_TEXT = 'tokentrim_plain_english_v1';

function loadSavedLines(): WorkloadLine[] {
  try {
    const raw = localStorage.getItem(STORAGE_KEY_LINES);
    if (raw) {
      const parsed = JSON.parse(raw);
      if (Array.isArray(parsed) && parsed.length > 0) return parsed;
    }
  } catch {
    // Ignore corrupt localStorage
  }
  return [createEmptyWorkloadLine(1)];
}

function loadSavedText(): string {
  try {
    return localStorage.getItem(STORAGE_KEY_TEXT) || '';
  } catch {
    return '';
  }
}

function getPublicReportIdFromPath(): string | null {
  const match = window.location.pathname.match(/^\/r\/([^/]+)\/?$/);
  return match ? decodeURIComponent(match[1]) : null;
}

export function App() {
  const publicReportId = getPublicReportIdFromPath();

  const [plainText, setPlainText] = useState<string>(loadSavedText);
  const [lines, setLines] = useState<WorkloadLine[]>(loadSavedLines);
  const [parsing, setParsing] = useState(false);
  const [fallbackMessage, setFallbackMessage] = useState<string | null>(null);
  const [reviewNotice, setReviewNotice] = useState(false);

  const [calculating, setCalculating] = useState(false);
  const [calcError, setCalcError] = useState<string | null>(null);
  const [result, setResult] = useState<CalculateResponse | null>(null);

  const [publicReport, setPublicReport] = useState<PublicReportResponse | null>(null);
  const [publicError, setPublicError] = useState<string | null>(null);
  const [loadingPublic, setLoadingPublic] = useState(Boolean(publicReportId));

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY_LINES, JSON.stringify(lines));
    } catch {
      // Ignore storage quota errors
    }
  }, [lines]);

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY_TEXT, plainText);
    } catch {
      // Ignore storage quota errors
    }
  }, [plainText]);

  useEffect(() => {
    if (!publicReportId) return;
    setLoadingPublic(true);
    getPublicReport(publicReportId)
      .then((data) => {
        setPublicReport(data);
        setPublicError(null);
      })
      .catch((err) => {
        setPublicError(err instanceof Error ? err.message : 'Report not found.');
      })
      .finally(() => setLoadingPublic(false));
  }, [publicReportId]);

  const handleParse = async () => {
    setParsing(true);
    setFallbackMessage(null);
    setReviewNotice(false);
    const res = await parseWorkload(plainText);
    if (res.status === 'ok' && res.lines.length > 0) {
      setLines(res.lines);
      setReviewNotice(true);
      setResult(null);
    } else {
      setFallbackMessage(
        res.message || 'Could not extract workload automatically. Please use the manual form below.'
      );
    }
    setParsing(false);
  };

  const handleCalculate = async () => {
    setCalculating(true);
    setCalcError(null);
    try {
      const calc = await calculateCosts(lines);
      setResult(calc);
    } catch (err) {
      setCalcError(err instanceof Error ? err.message : 'Failed to calculate costs.');
    } finally {
      setCalculating(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <header className="border-b border-slate-800/80 bg-slate-950/90 backdrop-blur">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-4 sm:px-6">
          <a href="/" className="flex items-center gap-2.5 text-white no-underline">
            <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-teal-500 text-slate-950">
              <Zap className="h-5 w-5" aria-hidden="true" />
            </span>
            <div>
              <span className="text-lg font-bold tracking-tight">TokenTrim</span>
              <span className="ml-2 text-xs font-medium text-teal-400">by Meterline</span>
            </div>
          </a>
          <span className="hidden text-xs text-slate-400 sm:inline">
            Free LLM API Cost Optimizer • No login required
          </span>
        </div>
      </header>

      <main className="mx-auto max-w-5xl px-4 py-8 sm:px-6">
        {publicReportId ? (
          <div className="space-y-6">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h1 className="text-2xl font-bold text-white">Shared LLM Cost Report</h1>
                <p className="mt-1 text-sm text-slate-400">
                  Public snapshot (email and company details are stripped).
                </p>
              </div>
              <a
                href="/"
                className="inline-flex items-center gap-2 rounded-xl border border-slate-700 bg-slate-900 px-4 py-2 text-sm font-medium text-slate-200 hover:bg-slate-800"
              >
                <ArrowLeft className="h-4 w-4" aria-hidden="true" />
                Optimize your own stack
              </a>
            </div>

            {loadingPublic && <p className="text-sm text-slate-400">Loading report...</p>}
            {publicError && (
              <div role="alert" className="rounded-xl border border-rose-500/40 bg-rose-950/30 p-4 text-sm text-rose-300">
                {publicError}
              </div>
            )}
            {publicReport && (
              <ResultsView
                result={publicReport.calculation}
                lines={publicReport.workload_lines}
                isPublicView
              />
            )}
          </div>
        ) : (
          <div className="space-y-8">
            <div className="max-w-2xl">
              <h1 className="text-3xl font-extrabold tracking-tight text-white sm:text-4xl">
                Stop overpaying for frontier models on every API call.
              </h1>
              <p className="mt-3 text-base text-slate-300">
                See what you spend today, which cheaper models meet your quality bar, and how much prompt caching,
                batching, and routing can save—instantly.
              </p>
            </div>

            <PlainEnglishIntake
              value={plainText}
              onChange={setPlainText}
              onParse={handleParse}
              loading={parsing}
              fallbackMessage={fallbackMessage}
            />

            <CsvImportCard
              onImport={(importedLines) => {
                setLines(importedLines);
                setReviewNotice(true);
                setResult(null);
              }}
            />

            <WorkloadForm
              lines={lines}
              onChange={(next) => {
                setLines(next);
                setResult(null);
              }}
              onCalculate={handleCalculate}
              calculating={calculating}
              error={calcError}
              reviewNotice={reviewNotice}
            />

            {result && <ResultsView result={result} lines={lines} />}
          </div>
        )}
      </main>

      <footer className="mt-16 border-t border-slate-900 py-6 text-center text-xs text-slate-500">
        TokenTrim by Meterline • Deterministic pricing engine backed by published provider rate cards.
      </footer>
    </div>
  );
}

export default App;
