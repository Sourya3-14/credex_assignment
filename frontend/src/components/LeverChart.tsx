import type { LeverBreakdown } from '../types/api';

interface LeverChartProps {
  levers: LeverBreakdown;
}

const LEVER_LABELS: { key: keyof LeverBreakdown; label: string; color: string }[] = [
  { key: 'downgrade', label: 'Model Downgrade', color: 'bg-teal-400' },
  { key: 'caching', label: 'Prompt Caching', color: 'bg-sky-400' },
  { key: 'batch', label: 'Batch Pricing (24h)', color: 'bg-indigo-400' },
  { key: 'routing', label: 'Smart Routing (30% split)', color: 'bg-violet-400' },
  { key: 'committed_capacity', label: 'Meterline Committed (20%)', color: 'bg-emerald-400' },
];

export function LeverChart({ levers }: LeverChartProps) {
  const maxVal = Math.max(
    1,
    levers.downgrade,
    levers.caching,
    levers.batch,
    levers.routing,
    levers.committed_capacity
  );

  return (
    <section
      aria-labelledby="lever-chart-heading"
      className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6 shadow-lg"
    >
      <h3 id="lever-chart-heading" className="text-base font-semibold text-white">
        Monthly savings by optimization lever
      </h3>
      <p className="mt-1 text-xs text-slate-400">
        Applied sequentially (downgrade → caching → batch → routing → committed capacity) with zero double-counting.
      </p>

      <div className="mt-5 space-y-3.5" role="list">
        {LEVER_LABELS.map((item) => {
          const val = levers[item.key];
          const pct = Math.max(val > 0 ? 3 : 0, Math.round((val / maxVal) * 100));
          return (
            <div key={item.key} role="listitem">
              <div className="flex items-center justify-between text-xs font-medium">
                <span className="text-slate-300">{item.label}</span>
                <span className="text-slate-100">${val.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}/mo</span>
              </div>
              <div className="mt-1.5 h-3 w-full overflow-hidden rounded-full bg-slate-800">
                <div
                  className={`h-full rounded-full ${item.color} transition-all duration-500`}
                  style={{ width: `${pct}%` }}
                />
              </div>
            </div>
          );
        })}
      </div>
    </section>
  );
}
