import { Sparkles, AlertTriangle } from 'lucide-react';

interface PlainEnglishIntakeProps {
  value: string;
  onChange: (val: string) => void;
  onParse: () => void;
  loading: boolean;
  fallbackMessage: string | null;
}

const EXAMPLE_TEXT =
  'We run a support bot on GPT-4-class models, about 40k chats a month, long system prompt, and a nightly job that tags 200k tickets.';

export function PlainEnglishIntake({
  value,
  onChange,
  onParse,
  loading,
  fallbackMessage,
}: PlainEnglishIntakeProps) {
  return (
    <section
      aria-labelledby="intake-heading"
      className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6 shadow-lg"
    >
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 id="intake-heading" className="text-lg font-semibold text-white flex items-center gap-2">
            <Sparkles className="h-5 w-5 text-teal-400" aria-hidden="true" />
            Describe your LLM workload in plain English
          </h2>
          <p className="mt-1 text-sm text-slate-400">
            Skip guessing token math. We&apos;ll extract the fields for you to review before calculating.
          </p>
        </div>
        <button
          type="button"
          onClick={() => onChange(EXAMPLE_TEXT)}
          className="rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs font-medium text-teal-300 hover:bg-slate-700 focus:outline-none focus:ring-2 focus:ring-teal-500"
        >
          Use example
        </button>
      </div>

      <div className="mt-4">
        <label htmlFor="plain-english-input" className="sr-only">
          Describe your LLM workload
        </label>
        <textarea
          id="plain-english-input"
          rows={3}
          maxLength={2000}
          value={value}
          onChange={(e) => onChange(e.target.value)}
          placeholder={EXAMPLE_TEXT}
          className="w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-sm text-slate-100 placeholder-slate-500 focus:border-teal-500 focus:outline-none focus:ring-2 focus:ring-teal-500/40"
        />
        <div className="mt-2 flex flex-wrap items-center justify-between gap-3">
          <span className="text-xs text-slate-400">{value.length}/2000 characters</span>
          <button
            type="button"
            disabled={loading || value.trim().length < 5}
            onClick={onParse}
            className="inline-flex items-center gap-2 rounded-xl bg-teal-500 px-4 py-2 text-sm font-semibold text-slate-950 transition hover:bg-teal-400 disabled:cursor-not-allowed disabled:opacity-50 focus:outline-none focus:ring-2 focus:ring-teal-400"
          >
            <Sparkles className="h-4 w-4" aria-hidden="true" />
            {loading ? 'Extracting workload...' : 'Extract fields with AI'}
          </button>
        </div>
      </div>

      {fallbackMessage && (
        <div
          role="alert"
          className="mt-4 flex items-start gap-3 rounded-xl border border-amber-500/40 bg-amber-950/40 p-3.5 text-sm text-amber-200"
        >
          <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-400" aria-hidden="true" />
          <span>{fallbackMessage}</span>
        </div>
      )}
    </section>
  );
}
