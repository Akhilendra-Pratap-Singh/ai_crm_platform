export type SegmentLogic = "AND" | "OR";

export type SegmentOperator =
  | "eq"
  | "neq"
  | "gt"
  | "gte"
  | "lt"
  | "lte"
  | "contains"
  | "within_days"
  | "not_within_days";

export type SegmentField =
  | "name"
  | "email"
  | "city"
  | "total_spend"
  | "order_count"
  | "last_order_date"
  | "avg_order_value"
  | "health_score"
  | "churn_risk"
  | "created_at";

export interface SegmentCondition {
  field: string;
  operator: string;
  value: string | number;
}

export interface SegmentRules {
  logic: SegmentLogic;
  conditions: SegmentCondition[];
}

export interface SegmentPreviewRequest {
  rules: SegmentRules;
}

export interface SegmentSampleCustomer {
  id: string;
  name: string;
  totalSpend: number;
  lastOrderDate: string | null;
  city: string | null;
}

export interface SegmentPreviewResponse {
  audienceCount: number;
  sample: SegmentSampleCustomer[];
}

export interface SegmentCreate {
  name: string;
  description?: string | null;
  rules: SegmentRules;
  createdBy?: "manual" | "ai";
}

export interface SegmentResponse {
  id: string;
  name: string;
  description: string | null;
  audienceCount: number;
  createdBy: string;
  createdAt: string;
}

export interface SegmentDetailResponse extends SegmentResponse {
  rules: SegmentRules;
}

export interface SegmentListResponse {
  data: SegmentResponse[];
}
