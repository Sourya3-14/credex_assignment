import type { WorkloadLine } from '../types/api';

interface AggregatedModel {
  provider: string;
  model: string;
  displayName: string;
  requests: number;
  inputTokens: number;
  outputTokens: number;
  cachedTokens: number;
}

function splitCsvLine(line: string): string[] {
  const result: string[] = [];
  let current = '';
  let inQuotes = false;

  for (let i = 0; i < line.length; i += 1) {
    const ch = line[i];
    if (ch === '"') {
      if (inQuotes && line[i + 1] === '"') {
        current += '"';
        i += 1;
      } else {
        inQuotes = !inQuotes;
      }
    } else if (ch === ',' && !inQuotes) {
      result.push(current.trim());
      current = '';
    } else {
      current += ch;
    }
  }
  result.push(current.trim());
  return result;
}

function mapRawModelToCatalog(rawModel: string): { provider: string; model: string; displayName: string } {
  const m = rawModel.toLowerCase().trim();

  if (m.includes('gpt-6.3') || m.includes('astra')) {
    return { provider: 'openai', model: 'gpt-6.3-astra', displayName: 'GPT-6.3 Astra' };
  }
  if (m.includes('gpt-6.2') || m.includes('sol')) {
    return { provider: 'openai', model: 'gpt-6.2-sol', displayName: 'GPT-6.2 Sol' };
  }
  if (m.includes('gpt-6-luna') || m.includes('luna')) {
    return { provider: 'openai', model: 'gpt-6-luna', displayName: 'GPT-6 Luna' };
  }
  if (m.includes('gpt-4o-mini') || m.includes('gpt-4.1-mini')) {
    return { provider: 'openai', model: 'gpt-4o-mini', displayName: 'GPT-4o mini' };
  }
  if (m.includes('gpt-4') || m.includes('gpt-5')) {
    return { provider: 'openai', model: 'gpt-4o', displayName: 'GPT-4o' };
  }
  if (m.includes('opus')) {
    return { provider: 'anthropic', model: 'claude-opus-5-5', displayName: 'Claude Opus 5.5' };
  }
  if (m.includes('sonnet')) {
    return { provider: 'anthropic', model: 'claude-sonnet-5-5', displayName: 'Claude Sonnet 5.5' };
  }
  if (m.includes('haiku')) {
    return { provider: 'anthropic', model: 'claude-haiku-5-5', displayName: 'Claude Haiku 5.5' };
  }
  if (m.includes('carbon')) {
    return { provider: 'google', model: 'gemini-4-carbon', displayName: 'Gemini 4 Carbon' };
  }
  if (m.includes('flash-lite')) {
    return { provider: 'google', model: 'gemini-3.5-flash-lite', displayName: 'Gemini 3.5 Flash-Lite' };
  }
  if (m.includes('gemini')) {
    return { provider: 'google', model: 'gemini-3.8-flash', displayName: 'Gemini 3.8 Flash' };
  }
  if (m.includes('mistral-large')) {
    return { provider: 'mistral', model: 'mistral-large-4-0', displayName: 'Mistral Large 4' };
  }
  if (m.includes('mistral-small')) {
    return { provider: 'mistral', model: 'mistral-small-4-0-26-03', displayName: 'Mistral Small 4' };
  }
  if (m.includes('deepseek-v4') || m.includes('deepseek-reasoner')) {
    return { provider: 'deepseek', model: 'deepseek-v4-pro', displayName: 'DeepSeek-V4-Pro' };
  }
  if (m.includes('deepseek')) {
    return { provider: 'deepseek', model: 'deepseek-flash', displayName: 'DeepSeek-V4.1-Flash' };
  }

  // Fallback to GPT-4o if an unrecognized model string is exported
  return { provider: 'openai', model: 'gpt-4o', displayName: rawModel };
}

function findColumnIndex(headers: string[], candidates: string[]): number {
  for (const candidate of candidates) {
    const idx = headers.indexOf(candidate);
    if (idx !== -1) return idx;
  }
  return -1;
}

export function parseUsageCsv(csvText: string): WorkloadLine[] {
  const rawLines = csvText
    .replace(/\r\n/g, '\n')
    .replace(/\r/g, '\n')
    .split('\n')
    .map((l) => l.trim())
    .filter((l) => l.length > 0);

  if (rawLines.length < 2) {
    throw new Error('CSV must contain a header row and at least one usage row.');
  }

  const headers = splitCsvLine(rawLines[0]).map((h) => h.toLowerCase().replace(/\s+/g, '_'));

  const modelIdx = findColumnIndex(headers, ['model', 'model_id', 'model_name']);
  const reqIdx = findColumnIndex(headers, ['n_requests', 'requests', 'num_requests', 'request_count', 'message_count']);
  const inIdx = findColumnIndex(headers, [
    'n_context_tokens_total',
    'input_tokens',
    'prompt_tokens',
    'uncached_input_tokens',
  ]);
  const outIdx = findColumnIndex(headers, [
    'n_generated_tokens_total',
    'output_tokens',
    'completion_tokens',
  ]);
  const cacheIdx = findColumnIndex(headers, [
    'n_cached_context_tokens_total',
    'cache_read_input_tokens',
    'cached_tokens',
    'cached_input_tokens',
  ]);

  if (modelIdx === -1 || inIdx === -1 || outIdx === -1) {
    throw new Error(
      'Could not find required columns (model, input_tokens / n_context_tokens_total, output_tokens / n_generated_tokens_total).'
    );
  }

  const grouped = new Map<string, AggregatedModel>();

  for (let i = 1; i < rawLines.length; i += 1) {
    const cols = splitCsvLine(rawLines[i]);
    const rawModel = cols[modelIdx];
    if (!rawModel) continue;

    const inputTokens = Math.max(0, Number(cols[inIdx]) || 0);
    const outputTokens = Math.max(0, Number(cols[outIdx]) || 0);
    const cachedTokens = cacheIdx !== -1 ? Math.max(0, Number(cols[cacheIdx]) || 0) : 0;
    const requests = reqIdx !== -1 ? Math.max(1, Number(cols[reqIdx]) || 1) : 1;

    if (inputTokens === 0 && outputTokens === 0) continue;

    const mapped = mapRawModelToCatalog(rawModel);
    const key = `${mapped.provider}:${mapped.model}`;
    const existing = grouped.get(key);
    if (existing) {
      existing.requests += requests;
      existing.inputTokens += inputTokens;
      existing.outputTokens += outputTokens;
      existing.cachedTokens += cachedTokens;
    } else {
      grouped.set(key, {
        provider: mapped.provider,
        model: mapped.model,
        displayName: mapped.displayName,
        requests,
        inputTokens,
        outputTokens,
        cachedTokens,
      });
    }
  }

  if (grouped.size === 0) {
    throw new Error('No non-zero token usage rows were found in this CSV.');
  }

  return Array.from(grouped.values()).map((item) => {
    const totalInput = item.inputTokens + item.cachedTokens;
    const avgIn = Math.max(1, Math.round(totalInput / item.requests));
    const avgOut = Math.max(1, Math.round(item.outputTokens / item.requests));
    const cacheShare =
      totalInput > 0 ? Math.min(1, Math.round((item.cachedTokens / totalInput) * 100) / 100) : 0;

    return {
      name: `${item.displayName} (CSV Import)`,
      provider: item.provider,
      model: item.model,
      requests_per_month: item.requests,
      avg_input_tokens: avgIn,
      avg_output_tokens: avgOut,
      task_type: 'chat',
      quality_requirement: 'good_enough',
      repeated_prefix_share: cacheShare,
      batch_eligible_share: 0,
      inferred_fields: ['task_type', 'quality_requirement', 'batch_eligible_share'],
    };
  });
}

export const SAMPLE_USAGE_CSV = `model,n_requests,n_context_tokens_total,n_generated_tokens_total,n_cached_context_tokens_total
gpt-4o,40000,60000000,12000000,20000000
claude-sonnet-5-5,15000,30000000,9000000,0`;
