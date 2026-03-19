export type LeadSource =
  | "whatsapp"
  | "email"
  | "csv_import"
  | "crm_sync"
  | "referral"
  | "website_form";

export type LeadStatus =
  | "new"
  | "engaged"
  | "qualified"
  | "opportunity"
  | "proposal"
  | "won"
  | "lost"
  | "dormant";

export interface Lead {
  id: string;
  full_name: string;
  company_name: string | null;
  email: string | null;
  phone: string | null;
  source: LeadSource;
  status: LeadStatus;
  campaign_id: string | null;
  score: number;
  score_reasoning: {
    components?: Record<string, number>;
    reasons?: string[];
    next_best_actions?: string[];
  };
  behavior_summary: Record<string, unknown>;
  recommended_next_step: string | null;
  expected_value: number;
  owner: string | null;
  tags: string[];
  notes: string | null;
  metadata: Record<string, unknown>;
  created_at: string;
  updated_at: string;
  last_contacted_at: string | null;
  last_interaction_at: string | null;
}

export interface Interaction {
  id: string;
  lead_id: string;
  channel: string;
  direction: string;
  kind: string;
  subject: string | null;
  content: string;
  sentiment: number;
  occurred_at: string;
  metadata: Record<string, unknown>;
}

export interface LeadDetail {
  lead: Lead;
  interactions: Interaction[];
}

export interface PipelineLeadCard {
  id: string;
  full_name: string;
  company_name: string | null;
  score: number;
  expected_value: number;
  recommended_next_step: string | null;
  owner: string | null;
  source: LeadSource;
}

export interface PipelineResponse {
  stages: Record<string, PipelineLeadCard[]>;
}

export interface Campaign {
  id: string;
  name: string;
  slug: string;
  channel: string;
  status: string;
  budget: number;
  goals: Record<string, unknown>;
  metadata: Record<string, unknown>;
  started_at: string;
  ended_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface CampaignPerformance {
  campaign_id: string;
  name: string;
  channel: string;
  status: string;
  budget: number;
  leads: number;
  qualified_leads: number;
  won_deals: number;
  revenue: number;
  pipeline_value: number;
  conversion_rate: number;
  roi_pct: number;
}

export interface Overview {
  total_leads: number;
  hot_leads: number;
  open_opportunities: number;
  won_revenue: number;
  average_score: number;
  followups_overdue: number;
  active_alerts: number;
  stage_distribution: Record<string, number>;
  channel_mix: Record<string, number>;
  revenue_trend: Record<string, number>;
}

export interface RevenueAttribution {
  source: string;
  campaign_name: string;
  revenue: number;
  deals: number;
  average_deal_size: number;
  revenue_share_pct: number;
}

export interface LifecycleMetrics {
  average_hours_to_first_response: number;
  average_days_to_win: number;
  stale_active_leads: number;
  conversion_rate_by_source: Record<string, number>;
  lifecycle_stage_counts: Record<string, number>;
}

export interface AutomationEvent {
  id: string;
  lead_id: string | null;
  event_type: string;
  rule_name: string;
  action: string;
  status: string;
  description: string;
  payload: Record<string, unknown>;
  requires_human_review: boolean;
  created_at: string;
  executed_at: string | null;
}

export interface AutomationRunResponse {
  triggered_events: number;
  executed_messages: number;
  created_alerts: number;
  skipped_events: number;
}

export interface Recommendation {
  channel: string;
  subject: string;
  body: string;
  rationale: string;
  confidence: number;
}
