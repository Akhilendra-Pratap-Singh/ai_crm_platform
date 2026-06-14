import type { PaginationMeta } from "./common";

export type ChurnRisk = "low" | "medium" | "high";

export interface Customer {
  id: string;
  name: string;
  email: string;
  phone: string | null;
  city: string | null;
  totalSpend: number;
  orderCount: number;
  lastOrderDate: string | null;
  avgOrderValue: number;
  healthScore: number;
  churnRisk: ChurnRisk;
  createdAt: string;
}

export interface CustomerListResponse {
  data: Customer[];
  pagination: PaginationMeta;
}

export interface OrderItem {
  name: string;
  qty: number;
  price: number;
}

export interface CustomerOrderSummary {
  id: string;
  orderDate: string;
  totalAmount: number;
  items: OrderItem[];
}

export interface CustomerCommunication {
  id: string;
  campaignId: string;
  campaignName: string;
  channel: string;
  status: string;
  sentAt: string | null;
  deliveredAt: string | null;
  openedAt: string | null;
}

export interface CustomerDetailResponse {
  customer: Customer;
  orders: CustomerOrderSummary[];
  communications: CustomerCommunication[];
}

export interface CustomerListParams {
  page?: number;
  limit?: number;
  search?: string;
  sortBy?: string;
  sortOrder?: "asc" | "desc";
  city?: string;
  churnRisk?: ChurnRisk;
}
