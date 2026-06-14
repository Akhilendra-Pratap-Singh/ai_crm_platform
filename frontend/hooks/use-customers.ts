import { useQuery } from "@tanstack/react-query";

import { api } from "@/lib/api";
import type { CustomerDetailResponse, CustomerListParams, CustomerListResponse } from "@/types/customer";

export function useCustomers(params: CustomerListParams) {
  return useQuery({
    queryKey: ["customers", params],
    queryFn: () =>
      api.get<CustomerListResponse>("/api/customers", {
        page: params.page,
        limit: params.limit,
        search: params.search,
        sortBy: params.sortBy,
        sortOrder: params.sortOrder,
        city: params.city,
        churnRisk: params.churnRisk,
      }),
  });
}

export function useCustomer(id: string | undefined) {
  return useQuery({
    queryKey: ["customer", id],
    queryFn: () => api.get<CustomerDetailResponse>(`/api/customers/${id}`),
    enabled: !!id,
  });
}
