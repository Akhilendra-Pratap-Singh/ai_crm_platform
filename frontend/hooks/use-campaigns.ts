import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api } from "@/lib/api";
import type {
  CampaignCreate,
  CampaignDetailResponse,
  CampaignListResponse,
  CampaignPredictResponse,
  CampaignResponse,
  Channel,
} from "@/types/campaign";

export function useCampaigns(params: { page?: number; limit?: number; status?: string } = {}) {
  return useQuery({
    queryKey: ["campaigns", params],
    queryFn: () =>
      api.get<CampaignListResponse>("/api/campaigns", {
        page: params.page,
        limit: params.limit,
        status: params.status,
      }),
  });
}

export function useCampaign(id: string | undefined) {
  return useQuery({
    queryKey: ["campaign", id],
    queryFn: () => api.get<CampaignDetailResponse>(`/api/campaigns/${id}`),
    enabled: !!id,
    refetchInterval: (query) => {
      const status = query.state.data?.campaign.status;
      return status === "sending" ? 3000 : false;
    },
  });
}

export function useCreateCampaign() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (data: CampaignCreate) => api.post<CampaignResponse>("/api/campaigns", data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["campaigns"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
    },
  });
}

export function usePredictCampaign() {
  return useMutation({
    mutationFn: (data: { segmentId: string; channel: Channel }) =>
      api.post<CampaignPredictResponse>("/api/campaigns/predict", data),
  });
}
