import { useQuery } from "@tanstack/react-query";

import { api } from "@/lib/api";
import type { DashboardStatsResponse } from "@/types/analytics";

export function useDashboard() {
  return useQuery({
    queryKey: ["dashboard"],
    queryFn: () => api.get<DashboardStatsResponse>("/api/analytics/dashboard"),
  });
}
