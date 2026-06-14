import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api } from "@/lib/api";
import type {
  SegmentCreate,
  SegmentDetailResponse,
  SegmentListResponse,
  SegmentPreviewResponse,
  SegmentRules,
} from "@/types/segment";

export function useSegments() {
  return useQuery({
    queryKey: ["segments"],
    queryFn: () => api.get<SegmentListResponse>("/api/segments"),
  });
}

export function useSegment(id: string | undefined) {
  return useQuery({
    queryKey: ["segment", id],
    queryFn: () => api.get<SegmentDetailResponse>(`/api/segments/${id}`),
    enabled: !!id,
  });
}

export function useSegmentPreview(rules: SegmentRules | null) {
  return useQuery({
    queryKey: ["segment-preview", rules],
    queryFn: () => api.post<SegmentPreviewResponse>("/api/segments/preview", { rules }),
    enabled: !!rules && rules.conditions.length > 0,
  });
}

export function useCreateSegment() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (data: SegmentCreate) => api.post<SegmentDetailResponse>("/api/segments", data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["segments"] });
    },
  });
}
