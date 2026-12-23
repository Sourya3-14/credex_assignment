export type TaskType =
  | 'chat'
  | 'classification_extraction'
  | 'summarisation'
  | 'code_generation'
  | 'rag_qa'
  | 'agentic_multi_step';

export type QualityRequirement =
  | 'must_stay_frontier'
  | 'good_enough'
  | 'cheapest_that_works';

export type QualityTier = 'frontier' | 'strong' | 'basic';

export interface WorkloadLine {
  name: string;
  provider: string;
  model: string;
  requests_per_month: number;
  avg_input_tokens: number;
  avg_output_tokens: number;
  task_type: TaskType;
  quality_requirement: QualityRequirement;
  repeated_prefix_share: number;
  batch_eligible_share: number;
  inferred_fields: string[];
}

export interface ParseWorkloadResponse {
  status: 'ok' | 'fallback';
  lines: WorkloadLine[];
  message: string | null;
  model_used: string | null;
}

export interface LeverBreakdown {
  downgrade: number;
  caching: number;
  batch: number;
  routing: number;
  committed_capacity: number;
}

export interface ModelOption {
  provider: string;
  model: string;
  display_name: string;
  quality_tier: QualityTier;
  monthly_cost: number;
  trade_off: string;
}

export interface LineCalculationResult {
  name: string;
  current_provider: string;
  current_model: string;
  current_monthly_cost: number;
  recommended_provider: string;
  recommended_model: string;
  optimized_monthly_cost: number;
  monthly_savings: number;
  reason: string;
  levers: LeverBreakdown;
  top_options: ModelOption[];
}

export interface CalculateResponse {
  current_monthly_spend: number;
  optimized_monthly_spend: number;
  monthly_savings: number;
  annual_savings: number;
  savings_tier: 'high_savings' | 'standard_savings' | 'already_efficient';
  meterline_discount_pct: number;
  lever_totals: LeverBreakdown;
  lines: LineCalculationResult[];
}

export interface SaveReportRequest {
  email: string;
  company_name?: string | null;
  role?: string | null;
  spend_band?: string | null;
  lines: WorkloadLine[];
}

export interface SaveReportResponse {
  report_id: string;
  public_url: string;
  email_sent: boolean;
  calculation: CalculateResponse;
}

export interface PublicReportResponse {
  report_id: string;
  created_at: string;
  workload_lines: WorkloadLine[];
  calculation: CalculateResponse;
}
