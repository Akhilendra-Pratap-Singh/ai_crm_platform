import type { Channel, CampaignStatus, CommunicationStatus } from "@/types/campaign";
import type { ChurnRisk } from "@/types/customer";
import type { SegmentField, SegmentOperator } from "@/types/segment";

export const NAV_ITEMS = [
  { href: "/", label: "Dashboard" },
  { href: "/customers", label: "Customers" },
  { href: "/segments", label: "Segments" },
  { href: "/campaigns", label: "Campaigns" },
] as const;

export const CHANNELS: { value: Channel; label: string; emoji: string }[] = [
  { value: "whatsapp", label: "WhatsApp", emoji: "\u{1F4AC}" },
  { value: "sms", label: "SMS", emoji: "\u{1F4F1}" },
  { value: "email", label: "Email", emoji: "\u{1F4E7}" },
  { value: "rcs", label: "RCS", emoji: "\u{1F48E}" },
];

export const CHANNEL_LABELS: Record<Channel, string> = {
  whatsapp: "WhatsApp",
  sms: "SMS",
  email: "Email",
  rcs: "RCS",
};

export const MESSAGE_BODY_MAX_LENGTH: Record<Channel, number> = {
  whatsapp: 4096,
  sms: 160,
  email: 10000,
  rcs: 1000,
};

export const CAMPAIGN_STATUS_LABELS: Record<CampaignStatus, string> = {
  draft: "Draft",
  sending: "Sending",
  completed: "Completed",
  failed: "Failed",
};

export const CAMPAIGN_STATUS_VARIANT: Record<CampaignStatus, "default" | "secondary" | "destructive" | "outline"> = {
  draft: "outline",
  sending: "secondary",
  completed: "default",
  failed: "destructive",
};

export const CHURN_RISK_LABELS: Record<ChurnRisk, string> = {
  low: "Low",
  medium: "Medium",
  high: "High",
};

export const CHURN_RISK_COLORS: Record<ChurnRisk, string> = {
  low: "text-brand-success",
  medium: "text-brand-warning",
  high: "text-brand-danger",
};

export const COMMUNICATION_STATUS_LABELS: Record<CommunicationStatus, string> = {
  pending: "Pending",
  sent: "Sent",
  delivered: "Delivered",
  failed: "Failed",
  opened: "Opened",
  read: "Read",
  clicked: "Clicked",
};

export const DELIVERY_FUNNEL_STAGES = ["sent", "delivered", "opened", "read", "clicked", "failed"] as const;

// Mirrors backend SEGMENT_FIELDS (app/utils/constants.py)
export const SEGMENT_FIELD_OPERATORS: Record<SegmentField, SegmentOperator[]> = {
  name: ["contains"],
  email: ["contains"],
  city: ["eq", "neq"],
  total_spend: ["eq", "neq", "gt", "gte", "lt", "lte"],
  order_count: ["eq", "neq", "gt", "gte", "lt", "lte"],
  last_order_date: ["eq", "neq", "gt", "gte", "lt", "lte", "within_days", "not_within_days"],
  avg_order_value: ["eq", "neq", "gt", "gte", "lt", "lte"],
  health_score: ["eq", "neq", "gt", "gte", "lt", "lte"],
  churn_risk: ["eq", "neq"],
  created_at: ["eq", "neq", "gt", "gte", "lt", "lte", "within_days", "not_within_days"],
};

export const SEGMENT_FIELD_LABELS: Record<SegmentField, string> = {
  name: "Name",
  email: "Email",
  city: "City",
  total_spend: "Total Spend",
  order_count: "Order Count",
  last_order_date: "Last Order Date",
  avg_order_value: "Avg Order Value",
  health_score: "Health Score",
  churn_risk: "Churn Risk",
  created_at: "Created At",
};

export const SEGMENT_OPERATOR_LABELS: Record<SegmentOperator, string> = {
  eq: "is",
  neq: "is not",
  gt: "is greater than",
  gte: "is at least",
  lt: "is less than",
  lte: "is at most",
  contains: "contains",
  within_days: "within last (days)",
  not_within_days: "not within last (days)",
};
