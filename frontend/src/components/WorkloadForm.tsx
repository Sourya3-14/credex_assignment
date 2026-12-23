import { Plus, Trash2, Calculator } from 'lucide-react';
import {
  PROVIDERS,
  QUALITY_OPTIONS,
  TASK_TYPE_OPTIONS,
  createEmptyWorkloadLine,
} from '../data/models';
import type { QualityRequirement, TaskType, WorkloadLine } from '../types/api';

interface WorkloadFormProps {
  lines: WorkloadLine[];
  onChange: (lines: WorkloadLine[]) => void;
  onCalculate: () => void;
  calculating: boolean;
  error: string | null;
  reviewNotice: boolean;
}

function InferredBadge({ show }: { show: boolean }) {
  if (!show) return null;
  return (
    <span className="ml-2 inline-flex items-center rounded-full bg-teal-500/15 px-2 py-0.5 text-[11px] font-medium text-teal-300 ring-1 ring-inset ring-teal-500/30">
      Inferred
    </span>
  );
}

export function WorkloadForm({
  lines,
  onChange,
  onCalculate,
  calculating,
  error,
  reviewNotice,
}: WorkloadFormProps) {
  const updateLine = (index: number, patch: Partial<WorkloadLine>) => {
    const next = lines.map((line, i) => (i === index ? { ...line, ...patch } : line));
    onChange(next);
  };

  const handleProviderChange = (index: number, providerId: string) => {
    const provider = PROVIDERS.find((p) => p.id === providerId) || PROVIDERS[0];
    updateLine(index, {
      provider: provider.id,
      model: provider.models[0].id,
    });
  };

  const addLine = () => {
    onChange([...lines, createEmptyWorkloadLine(lines.length + 1)]);
  };

  const removeLine = (index: number) => {
    if (lines.length <= 1) return;
    onChange(lines.filter((_, i) => i !== index));
  };

  return (
    <section
      aria-labelledby="workload-form-heading"
      className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6 shadow-lg"
    >
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 id="workload-form-heading" className="text-lg font-semibold text-white">
            Workload lines
          </h2>
          <p className="mt-1 text-sm text-slate-400">
            Review or enter your current models, monthly volume, and pricing levers. State is saved automatically.
          </p>
        </div>
        <button
          type="button"
          onClick={addLine}
          className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-800 px-3 py-2 text-xs font-semibold text-slate-200 hover:bg-slate-700 focus:outline-none focus:ring-2 focus:ring-teal-500"
        >
          <Plus className="h-4 w-4" aria-hidden="true" />
          Add workload line
        </button>
      </div>

      {reviewNotice && (
        <div className="mt-4 rounded-xl border border-teal-500/30 bg-teal-950/30 p-3 text-sm text-teal-200">
          Fields extracted! Review any <strong className="font-semibold">Inferred</strong> values below, then click{' '}
          <strong className="font-semibold">Calculate Savings</strong>.
        </div>
      )}

      <div className="mt-5 space-y-6">
        {lines.map((line, idx) => {
          const providerObj = PROVIDERS.find((p) => p.id === line.provider) || PROVIDERS[0];
          const inferred = new Set(line.inferred_fields || []);

          return (
            <div
              key={idx}
              className="rounded-xl border border-slate-800 bg-slate-950/70 p-5"
            >
              <div className="flex items-center justify-between gap-3 border-b border-slate-800 pb-3">
                <div className="flex-1">
                  <label htmlFor={`line-name-${idx}`} className="sr-only">
                    Workload name
                  </label>
                  <input
                    id={`line-name-${idx}`}
                    type="text"
                    value={line.name}
                    onChange={(e) => updateLine(idx, { name: e.target.value })}
                    className="w-full max-w-xs rounded-lg border border-slate-800 bg-slate-900 px-3 py-1.5 text-sm font-semibold text-white focus:border-teal-500 focus:outline-none"
                  />
                </div>
                {lines.length > 1 && (
                  <button
                    type="button"
                    onClick={() => removeLine(idx)}
                    aria-label={`Remove ${line.name}`}
                    className="inline-flex items-center gap-1 rounded-lg px-2.5 py-1.5 text-xs font-medium text-rose-400 hover:bg-rose-950/50 focus:outline-none focus:ring-2 focus:ring-rose-500"
                  >
                    <Trash2 className="h-4 w-4" aria-hidden="true" />
                    Remove
                  </button>
                )}
              </div>

              <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
                <div>
                  <label htmlFor={`provider-${idx}`} className="block text-xs font-medium text-slate-300">
                    Provider
                    <InferredBadge show={inferred.has('provider')} />
                  </label>
                  <select
                    id={`provider-${idx}`}
                    value={providerObj.id}
                    onChange={(e) => handleProviderChange(idx, e.target.value)}
                    className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-slate-100 focus:border-teal-500 focus:outline-none"
                  >
                    {PROVIDERS.map((p) => (
                      <option key={p.id} value={p.id}>
                        {p.label}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label htmlFor={`model-${idx}`} className="block text-xs font-medium text-slate-300">
                    Current model
                    <InferredBadge show={inferred.has('model')} />
                  </label>
                  <select
                    id={`model-${idx}`}
                    value={line.model}
                    onChange={(e) => updateLine(idx, { model: e.target.value })}
                    className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-slate-100 focus:border-teal-500 focus:outline-none"
                  >
                    {providerObj.models.map((m) => (
                      <option key={m.id} value={m.id}>
                        {m.label}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label htmlFor={`requests-${idx}`} className="block text-xs font-medium text-slate-300">
                    Requests / month
                    <InferredBadge show={inferred.has('requests_per_month')} />
                  </label>
                  <input
                    id={`requests-${idx}`}
                    type="number"
                    min={1}
                    value={line.requests_per_month}
                    onChange={(e) =>
                      updateLine(idx, { requests_per_month: Math.max(1, Number(e.target.value) || 1) })
                    }
                    className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-slate-100 focus:border-teal-500 focus:outline-none"
                  />
                </div>

                <div>
                  <label htmlFor={`in-tokens-${idx}`} className="block text-xs font-medium text-slate-300">
                    Avg input tokens / req
                    <InferredBadge show={inferred.has('avg_input_tokens')} />
                  </label>
                  <input
                    id={`in-tokens-${idx}`}
                    type="number"
                    min={1}
                    value={line.avg_input_tokens}
                    onChange={(e) =>
                      updateLine(idx, { avg_input_tokens: Math.max(1, Number(e.target.value) || 1) })
                    }
                    className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-slate-100 focus:border-teal-500 focus:outline-none"
                  />
                </div>

                <div>
                  <label htmlFor={`out-tokens-${idx}`} className="block text-xs font-medium text-slate-300">
                    Avg output tokens / req
                    <InferredBadge show={inferred.has('avg_output_tokens')} />
                  </label>
                  <input
                    id={`out-tokens-${idx}`}
                    type="number"
                    min={1}
                    value={line.avg_output_tokens}
                    onChange={(e) =>
                      updateLine(idx, { avg_output_tokens: Math.max(1, Number(e.target.value) || 1) })
                    }
                    className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-slate-100 focus:border-teal-500 focus:outline-none"
                  />
                </div>

                <div>
                  <label htmlFor={`task-${idx}`} className="block text-xs font-medium text-slate-300">
                    Task type
                    <InferredBadge show={inferred.has('task_type')} />
                  </label>
                  <select
                    id={`task-${idx}`}
                    value={line.task_type}
                    onChange={(e) => updateLine(idx, { task_type: e.target.value as TaskType })}
                    className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-slate-100 focus:border-teal-500 focus:outline-none"
                  >
                    {TASK_TYPE_OPTIONS.map((t) => (
                      <option key={t.value} value={t.value}>
                        {t.label}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label htmlFor={`quality-${idx}`} className="block text-xs font-medium text-slate-300">
                    Quality requirement
                    <InferredBadge show={inferred.has('quality_requirement')} />
                  </label>
                  <select
                    id={`quality-${idx}`}
                    value={line.quality_requirement}
                    onChange={(e) =>
                      updateLine(idx, { quality_requirement: e.target.value as QualityRequirement })
                    }
                    className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-slate-100 focus:border-teal-500 focus:outline-none"
                  >
                    {QUALITY_OPTIONS.map((q) => (
                      <option key={q.value} value={q.value}>
                        {q.label}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label htmlFor={`prefix-${idx}`} className="block text-xs font-medium text-slate-300">
                    Repeated prefix (caching): {Math.round(line.repeated_prefix_share * 100)}%
                    <InferredBadge show={inferred.has('repeated_prefix_share')} />
                  </label>
                  <input
                    id={`prefix-${idx}`}
                    type="range"
                    min={0}
                    max={100}
                    value={Math.round(line.repeated_prefix_share * 100)}
                    onChange={(e) =>
                      updateLine(idx, { repeated_prefix_share: Number(e.target.value) / 100 })
                    }
                    className="mt-3 w-full accent-teal-400"
                  />
                </div>

                <div>
                  <label htmlFor={`batch-${idx}`} className="block text-xs font-medium text-slate-300">
                    Can wait up to 24h (batch): {Math.round(line.batch_eligible_share * 100)}%
                    <InferredBadge show={inferred.has('batch_eligible_share')} />
                  </label>
                  <input
                    id={`batch-${idx}`}
                    type="range"
                    min={0}
                    max={100}
                    value={Math.round(line.batch_eligible_share * 100)}
                    onChange={(e) =>
                      updateLine(idx, { batch_eligible_share: Number(e.target.value) / 100 })
                    }
                    className="mt-3 w-full accent-teal-400"
                  />
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {error && (
        <p role="alert" className="mt-4 text-sm font-medium text-rose-400">
          {error}
        </p>
      )}

      <div className="mt-6 flex justify-end">
        <button
          type="button"
          disabled={calculating}
          onClick={onCalculate}
          className="inline-flex items-center gap-2 rounded-xl bg-teal-500 px-6 py-3 text-sm font-semibold text-slate-950 shadow-md transition hover:bg-teal-400 disabled:opacity-50 focus:outline-none focus:ring-2 focus:ring-teal-400"
        >
          <Calculator className="h-4 w-4" aria-hidden="true" />
          {calculating ? 'Calculating...' : 'Calculate Savings'}
        </button>
      </div>
    </section>
  );
}
