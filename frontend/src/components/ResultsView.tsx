import { useState } from 'react';
import { ArrowRight, CheckCircle2, Copy, Mail, PhoneCall, Share2 } from 'lucide-react';
import { getApiBaseUrl, saveReport } from '../api/client';
import type { CalculateResponse, SaveReportResponse, WorkloadLine } from '../types/api';
import { LeverChart } from './LeverChart';

interface ResultsViewProps {
  result: CalculateResponse;
  lines: WorkloadLine[];
  isPublicView?: boolean;
}

const fmt = (n: number) =>
  `$${n.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

export function ResultsView({ result, lines, isPublicView = false }: ResultsViewProps) {
  const [email, setEmail] = useState('');
  const [companyName, setCompanyName] = useState('');
  const [role, setRole] = useState('');
  const [spendBand, setSpendBand] = useState('');
  const [saving, setSaving] = useState(false);
  const [saveError, setSaveError] = useState<string | null>(null);
  const [savedReport, setSavedReport] = useState<SaveReportResponse | null>(null);
  const [copied, setCopied] = useState(false);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaveError(null);
    setSaving(true);
    try {
      const res = await saveReport({
        email,
        company_name: companyName || null,
        role: role || null,
        spend_band: spendBand || null,
        lines,
      });
      setSavedReport(res);
    } catch (err) {
      setSaveError(err instanceof Error ? err.message : 'Could not save report.');
    } finally {
      setSaving(false);
    }
  };

  const shareUrl = savedReport
    ? `${getApiBaseUrl()}/r/${savedReport.report_id}`
    : '';

  const copyShareUrl = async () => {
    if (!shareUrl) return;
    await navigator.clipboard.writeText(shareUrl);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="space-y-6">
      {/* Headline Numbers */}
      <section aria-label="Headline savings" className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-2xl border border-slate-800 bg-slate-900/80 p-5">
          <p className="text-xs font-medium uppercase tracking-wider text-slate-400">Current Monthly Spend</p>
          <p className="mt-2 text-2xl font-bold text-slate-100">{fmt(result.current_monthly_spend)}</p>
        </div>
        <div className="rounded-2xl border border-slate-800 bg-slate-900/80 p-5">
          <p className="text-xs font-medium uppercase tracking-wider text-slate-400">Optimized Monthly Spend</p>
          <p className="mt-2 text-2xl font-bold text-teal-300">{fmt(result.optimized_monthly_spend)}</p>
        </div>
        <div className="rounded-2xl border border-teal-500/40 bg-teal-950/30 p-5">
          <p className="text-xs font-medium uppercase tracking-wider text-teal-300">Monthly Savings</p>
          <p className="mt-2 text-2xl font-bold text-white">{fmt(result.monthly_savings)}</p>
        </div>
        <div className="rounded-2xl border border-emerald-500/40 bg-emerald-950/30 p-5">
          <p className="text-xs font-medium uppercase tracking-wider text-emerald-300">Annual Savings</p>
          <p className="mt-2 text-2xl font-bold text-white">{fmt(result.annual_savings)}</p>
        </div>
      </section>

      {/* High Savings CTA (> $1,000/mo) or Already Efficient (< $50/mo) */}
      {result.savings_tier === 'high_savings' && (
        <section className="rounded-2xl border border-teal-500/50 bg-gradient-to-r from-teal-950/80 to-slate-900 p-6 shadow-lg">
          <div className="flex flex-col justify-between gap-4 md:flex-row md:items-center">
            <div>
              <span className="inline-flex items-center rounded-full bg-teal-500/20 px-2.5 py-0.5 text-xs font-semibold text-teal-300">
                High-Savings Workload ({fmt(result.annual_savings)}/yr)
              </span>
              <h3 className="mt-2 text-lg font-bold text-white">
                Capture this with Meterline&apos;s routing gateway &amp; committed capacity
              </h3>
              <p className="mt-1 text-sm text-slate-300">
                Meterline routes easy requests automatically and adds a flat 20% committed-use discount across providers.
              </p>
            </div>
            <a
              href="#save-report"
              className="inline-flex shrink-0 items-center gap-2 rounded-xl bg-teal-500 px-5 py-3 text-sm font-semibold text-slate-950 hover:bg-teal-400"
            >
              <PhoneCall className="h-4 w-4" aria-hidden="true" />
              Book a Meterline Call
            </a>
          </div>
        </section>
      )}

      {result.savings_tier === 'already_efficient' && (
        <section className="rounded-2xl border border-slate-700 bg-slate-900/90 p-6">
          <h3 className="text-base font-semibold text-white">Your stack is already efficient</h3>
          <p className="mt-1 text-sm text-slate-300">
            Estimated extra savings are under $50/month. We won&apos;t invent fake savings—save your stack below and
            we&apos;ll notify you when providers drop prices for your models.
          </p>
        </section>
      )}

      {/* Lever Contribution Chart */}
      <LeverChart levers={result.lever_totals} />

      {/* Per-Line Breakdown & Top 3 Options */}
      <section aria-labelledby="line-breakdown-heading" className="space-y-4">
        <h3 id="line-breakdown-heading" className="text-base font-semibold text-white">
          Per-line breakdown &amp; top 3 model options
        </h3>
        {result.lines.map((line, i) => (
          <div key={i} className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-800 pb-4">
              <div>
                <h4 className="text-base font-semibold text-white">{line.name}</h4>
                <p className="mt-1 flex flex-wrap items-center gap-2 text-sm text-slate-300">
                  <span className="font-mono text-slate-400">
                    {line.current_model} ({fmt(line.current_monthly_cost)}/mo)
                  </span>
                  <ArrowRight className="h-4 w-4 text-teal-400" aria-hidden="true" />
                  <span className="font-mono font-semibold text-teal-300">
                    {line.recommended_model} ({fmt(line.optimized_monthly_cost)}/mo)
                  </span>
                </p>
              </div>
              <span className="rounded-xl bg-teal-500/15 px-3 py-1.5 text-sm font-bold text-teal-300">
                Save {fmt(line.monthly_savings)}/mo
              </span>
            </div>

            <p className="mt-3 text-sm text-slate-300">{line.reason}</p>

            <div className="mt-4 overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-800 text-slate-400">
                    <th className="py-2 pr-4 font-medium">Option</th>
                    <th className="py-2 pr-4 font-medium">Quality Tier</th>
                    <th className="py-2 pr-4 font-medium">Base Monthly Cost</th>
                    <th className="py-2 font-medium">Trade-off</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60">
                  {line.top_options.map((opt) => (
                    <tr key={opt.model}>
                      <td className="py-2.5 pr-4 font-medium text-slate-100">{opt.display_name}</td>
                      <td className="py-2.5 pr-4 capitalize text-slate-300">{opt.quality_tier}</td>
                      <td className="py-2.5 pr-4 font-mono text-slate-200">{fmt(opt.monthly_cost)}</td>
                      <td className="py-2.5 text-slate-400">{opt.trade_off}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        ))}
      </section>

      {/* Post-Results Lead Capture & Share URL */}
      {!isPublicView && (
        <section
          id="save-report"
          aria-labelledby="save-report-heading"
          className="rounded-2xl border border-slate-800 bg-slate-900/80 p-6 shadow-lg"
        >
          <h3 id="save-report-heading" className="flex items-center gap-2 text-lg font-semibold text-white">
            <Share2 className="h-5 w-5 text-teal-400" aria-hidden="true" />
            {result.savings_tier === 'already_efficient'
              ? 'Tell me when prices drop for my stack'
              : 'Save & share this report'}
          </h3>
          <p className="mt-1 text-sm text-slate-400">
            Get a public URL (with your email &amp; company stripped) and a link emailed to you.
          </p>

          {savedReport ? (
            <div className="mt-4 rounded-xl border border-emerald-500/40 bg-emerald-950/30 p-4">
              <div className="flex items-center gap-2 text-sm font-semibold text-emerald-300">
                <CheckCircle2 className="h-5 w-5" aria-hidden="true" />
                Report saved! {savedReport.email_sent ? 'Link emailed to you.' : 'Ready to share below.'}
              </div>
              <div className="mt-3 flex flex-wrap items-center gap-2">
                <input
                  type="text"
                  readOnly
                  aria-label="Shareable report URL"
                  value={shareUrl}
                  className="flex-1 rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-xs font-mono text-slate-200"
                />
                <button
                  type="button"
                  onClick={copyShareUrl}
                  className="inline-flex items-center gap-1.5 rounded-lg bg-slate-800 px-3 py-2 text-xs font-semibold text-white hover:bg-slate-700"
                >
                  <Copy className="h-3.5 w-3.5" aria-hidden="true" />
                  {copied ? 'Copied!' : 'Copy link'}
                </button>
              </div>
            </div>
          ) : (
            <form onSubmit={handleSave} className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div>
                <label htmlFor="lead-email" className="block text-xs font-medium text-slate-300">
                  Work email *
                </label>
                <input
                  id="lead-email"
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="you@company.com"
                  className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100 focus:border-teal-500 focus:outline-none"
                />
              </div>

              <div>
                <label htmlFor="lead-company" className="block text-xs font-medium text-slate-300">
                  Company name (optional)
                </label>
                <input
                  id="lead-company"
                  type="text"
                  value={companyName}
                  onChange={(e) => setCompanyName(e.target.value)}
                  placeholder="Acme AI"
                  className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100 focus:border-teal-500 focus:outline-none"
                />
              </div>

              <div>
                <label htmlFor="lead-role" className="block text-xs font-medium text-slate-300">
                  Role (optional)
                </label>
                <input
                  id="lead-role"
                  type="text"
                  value={role}
                  onChange={(e) => setRole(e.target.value)}
                  placeholder="CTO / Staff Engineer"
                  className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100 focus:border-teal-500 focus:outline-none"
                />
              </div>

              <div>
                <label htmlFor="lead-spend" className="block text-xs font-medium text-slate-300">
                  Monthly LLM spend band (optional)
                </label>
                <select
                  id="lead-spend"
                  value={spendBand}
                  onChange={(e) => setSpendBand(e.target.value)}
                  className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100 focus:border-teal-500 focus:outline-none"
                >
                  <option value="">Prefer not to say</option>
                  <option value="<$500/mo">&lt; $500 / mo</option>
                  <option value="$500-$2k/mo">$500 – $2,000 / mo</option>
                  <option value="$2k-$10k/mo">$2,000 – $10,000 / mo</option>
                  <option value="$10k+/mo">$10,000+ / mo</option>
                </select>
              </div>

              {saveError && (
                <p role="alert" className="sm:col-span-2 text-sm text-rose-400">
                  {saveError}
                </p>
              )}

              <div className="sm:col-span-2 flex justify-end">
                <button
                  type="submit"
                  disabled={saving}
                  className="inline-flex items-center gap-2 rounded-xl bg-teal-500 px-5 py-2.5 text-sm font-semibold text-slate-950 hover:bg-teal-400 disabled:opacity-50"
                >
                  <Mail className="h-4 w-4" aria-hidden="true" />
                  {saving ? 'Saving...' : 'Email & Get Shareable Link'}
                </button>
              </div>
            </form>
          )}
        </section>
      )}
    </div>
  );
}
