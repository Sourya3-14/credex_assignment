import { useState } from 'react';
import { FileSpreadsheet, Upload, Download } from 'lucide-react';
import type { WorkloadLine } from '../types/api';
import { SAMPLE_USAGE_CSV, parseUsageCsv } from '../utils/csvImport';

interface CsvImportCardProps {
  onImport: (lines: WorkloadLine[]) => void;
}

export function CsvImportCard({ onImport }: CsvImportCardProps) {
  const [error, setError] = useState<string | null>(null);
  const [importedCount, setImportedCount] = useState<number | null>(null);

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setError(null);
    setImportedCount(null);

    try {
      const text = await file.text();
      const parsed = parseUsageCsv(text);
      onImport(parsed);
      setImportedCount(parsed.length);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to parse CSV file.');
    } finally {
      e.target.value = '';
    }
  };

  const downloadSample = () => {
    const blob = new Blob([SAMPLE_USAGE_CSV], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'sample-llm-usage.csv';
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <section
      aria-labelledby="csv-import-heading"
      className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5 shadow-md"
    >
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 id="csv-import-heading" className="flex items-center gap-2 text-base font-semibold text-white">
            <FileSpreadsheet className="h-4 w-4 text-teal-400" aria-hidden="true" />
            Or import an OpenAI / Anthropic usage CSV
          </h2>
          <p className="mt-1 text-xs text-slate-400">
            Parsed 100% in your browser—your usage export never leaves your device.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={downloadSample}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-800 px-3 py-2 text-xs font-medium text-slate-200 hover:bg-slate-700"
          >
            <Download className="h-3.5 w-3.5" aria-hidden="true" />
            Sample CSV
          </button>

          <label
            htmlFor="usage-csv-upload"
            className="inline-flex cursor-pointer items-center gap-1.5 rounded-xl bg-slate-800 px-3.5 py-2 text-xs font-semibold text-teal-300 ring-1 ring-inset ring-teal-500/40 hover:bg-slate-700"
          >
            <Upload className="h-3.5 w-3.5" aria-hidden="true" />
            Upload CSV
            <input
              id="usage-csv-upload"
              type="file"
              accept=".csv,text/csv"
              onChange={handleFileChange}
              className="sr-only"
            />
          </label>
        </div>
      </div>

      {importedCount !== null && (
        <p className="mt-3 text-xs font-medium text-teal-300">
          Imported {importedCount} workload {importedCount === 1 ? 'line' : 'lines'} from CSV—review the inferred task
          fields below.
        </p>
      )}
      {error && (
        <p role="alert" className="mt-3 text-xs font-medium text-rose-400">
          {error}
        </p>
      )}
    </section>
  );
}
