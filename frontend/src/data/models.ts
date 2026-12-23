import type { QualityRequirement, TaskType, WorkloadLine } from '../types/api';

export interface ProviderModels {
  id: string;
  label: string;
  models: { id: string; label: string; tier: string }[];
}

export const PROVIDERS: ProviderModels[] = [
  {
    id: 'openai',
    label: 'OpenAI',
    models: [
      { id: 'gpt-6.3-astra', label: 'GPT-6.3 Astra (Flagship)', tier: 'Flagship' },
      { id: 'gpt-6.2-sol', label: 'GPT-6.2 Sol (Mid)', tier: 'Mid' },
      { id: 'gpt-6-luna', label: 'GPT-6 Luna (Small)', tier: 'Small' },
      { id: 'gpt-4o', label: 'GPT-4o (Legacy)', tier: 'Legacy' },
      { id: 'gpt-4o-mini', label: 'GPT-4o mini (Legacy)', tier: 'Legacy' },
    ],
  },
  {
    id: 'anthropic',
    label: 'Anthropic',
    models: [
      { id: 'claude-opus-5-5', label: 'Claude Opus 5.5 (Flagship)', tier: 'Flagship' },
      { id: 'claude-sonnet-5-5', label: 'Claude Sonnet 5.5 (Mid)', tier: 'Mid' },
      { id: 'claude-haiku-5-5', label: 'Claude Haiku 5.5 (Small)', tier: 'Small' },
    ],
  },
  {
    id: 'google',
    label: 'Google (Gemini)',
    models: [
      { id: 'gemini-4-carbon', label: 'Gemini 4 Carbon (Flagship)', tier: 'Flagship' },
      { id: 'gemini-3.8-flash', label: 'Gemini 3.8 Flash (Mid)', tier: 'Mid' },
      { id: 'gemini-3.5-flash-lite', label: 'Gemini 3.5 Flash-Lite (Small)', tier: 'Small' },
    ],
  },
  {
    id: 'mistral',
    label: 'Mistral',
    models: [
      { id: 'mistral-large-4-0', label: 'Mistral Large 4 (Flagship)', tier: 'Flagship' },
      { id: 'mistral-small-4-0-26-03', label: 'Mistral Small 4 (Mid)', tier: 'Mid' },
      { id: 'ministral-3-3b-25-12', label: 'Ministral 3 3B (Small)', tier: 'Small' },
    ],
  },
  {
    id: 'deepseek',
    label: 'DeepSeek',
    models: [
      { id: 'deepseek-v4-pro', label: 'DeepSeek-V4-Pro (Flagship)', tier: 'Flagship' },
      { id: 'deepseek-flash', label: 'DeepSeek-V4.1-Flash (Small)', tier: 'Small' },
    ],
  },
  {
    id: 'together',
    label: 'Together AI (Open-Weight)',
    models: [
      { id: 'meta-muse-spark-open', label: 'Muse Spark Open 816B (Flagship)', tier: 'Flagship' },
      { id: 'meta-muse-glimmer', label: 'Muse Glimmer 30B (Mid)', tier: 'Mid' },
      { id: 'qwen3-5-9b', label: 'Qwen3.5 9B (Small)', tier: 'Small' },
    ],
  },
];

export const TASK_TYPE_OPTIONS: { value: TaskType; label: string }[] = [
  { value: 'chat', label: 'Chat / Assistant' },
  { value: 'classification_extraction', label: 'Classification / Extraction' },
  { value: 'summarisation', label: 'Summarisation' },
  { value: 'code_generation', label: 'Code Generation' },
  { value: 'rag_qa', label: 'RAG / Q&A' },
  { value: 'agentic_multi_step', label: 'Agentic / Multi-Step' },
];

export const QUALITY_OPTIONS: { value: QualityRequirement; label: string }[] = [
  { value: 'must_stay_frontier', label: 'Must stay frontier' },
  { value: 'good_enough', label: 'Good enough is fine' },
  { value: 'cheapest_that_works', label: 'Cheapest that works' },
];

export function createEmptyWorkloadLine(index = 1): WorkloadLine {
  return {
    name: `Workload ${index}`,
    provider: 'openai',
    model: 'gpt-6.3-astra',
    requests_per_month: 40000,
    avg_input_tokens: 1200,
    avg_output_tokens: 400,
    task_type: 'chat',
    quality_requirement: 'good_enough',
    repeated_prefix_share: 0.4,
    batch_eligible_share: 0.0,
    inferred_fields: [],
  };
}
