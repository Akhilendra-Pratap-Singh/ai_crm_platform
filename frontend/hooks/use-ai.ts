import { useMutation } from "@tanstack/react-query";

import { api } from "@/lib/api";
import type {
  DraftMessageRequest,
  DraftMessageResponse,
  RecommendChannelRequest,
  RecommendChannelResponse,
} from "@/types/copilot";

export function useDraftMessage() {
  return useMutation({
    mutationFn: (data: DraftMessageRequest) => api.post<DraftMessageResponse>("/api/ai/draft-message", data),
  });
}

export function useRecommendChannel() {
  return useMutation({
    mutationFn: (data: RecommendChannelRequest) =>
      api.post<RecommendChannelResponse>("/api/ai/recommend-channel", data),
  });
}
