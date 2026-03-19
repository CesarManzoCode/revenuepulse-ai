import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { apiClient } from "./client";
import type {
  AutomationEvent,
  AutomationRunResponse,
  Campaign,
  CampaignPerformance,
  Lead,
  LeadDetail,
  LifecycleMetrics,
  Overview,
  PipelineResponse,
  Recommendation,
  RevenueAttribution
} from "./types";

export const useOverview = () =>
  useQuery({
    queryKey: ["overview"],
    queryFn: () => apiClient<Overview>("/analytics/overview")
  });

export const useRevenueAttribution = () =>
  useQuery({
    queryKey: ["revenue-attribution"],
    queryFn: () => apiClient<RevenueAttribution[]>("/analytics/revenue-attribution")
  });

export const useLifecycleMetrics = () =>
  useQuery({
    queryKey: ["lifecycle"],
    queryFn: () => apiClient<LifecycleMetrics>("/analytics/lifecycle")
  });

export const useLeads = (search: string) =>
  useQuery({
    queryKey: ["leads", search],
    queryFn: () => apiClient<Lead[]>(`/leads${search ? `?q=${encodeURIComponent(search)}` : ""}`)
  });

export const useLeadDetail = (leadId: string | null) =>
  useQuery({
    queryKey: ["lead-detail", leadId],
    queryFn: () => apiClient<LeadDetail>(`/leads/${leadId}`),
    enabled: Boolean(leadId)
  });

export const useRecommendation = (leadId: string | null) =>
  useQuery({
    queryKey: ["recommendation", leadId],
    queryFn: () => apiClient<Recommendation>(`/leads/${leadId}/recommendation`),
    enabled: Boolean(leadId)
  });

export const usePipeline = () =>
  useQuery({
    queryKey: ["pipeline"],
    queryFn: () => apiClient<PipelineResponse>("/leads/pipeline")
  });

export const useCampaigns = () =>
  useQuery({
    queryKey: ["campaigns"],
    queryFn: () => apiClient<Campaign[]>("/campaigns")
  });

export const useCampaignPerformance = () =>
  useQuery({
    queryKey: ["campaign-performance"],
    queryFn: () => apiClient<CampaignPerformance[]>("/campaigns/performance")
  });

export const useAlerts = () =>
  useQuery({
    queryKey: ["alerts"],
    queryFn: () => apiClient<AutomationEvent[]>("/automation/alerts")
  });

export const useAutomationEvents = () =>
  useQuery({
    queryKey: ["automation-events"],
    queryFn: () => apiClient<AutomationEvent[]>("/automation/events")
  });

export const useRunAutomation = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: () =>
      apiClient<AutomationRunResponse>("/automation/run", {
        method: "POST"
      }),
    onSuccess: async () => {
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ["overview"] }),
        queryClient.invalidateQueries({ queryKey: ["alerts"] }),
        queryClient.invalidateQueries({ queryKey: ["automation-events"] }),
        queryClient.invalidateQueries({ queryKey: ["leads"] })
      ]);
    }
  });
};
