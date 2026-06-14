import type { PaginationMeta } from "./common";

export type Channel = "whatsapp" | "sms" | "email" | "rcs";

export type CampaignStatus = "draft" | "sending" | "completed" | "failed";

export type CommunicationStatus =
  | "pending"
  | "sent"
  | "delivered"
  | "failed"
  | "opened"
  | "read"
  | "clicked";

export interface CampaignCreate {
  name: string;
  segmentId: string;
  channel: Channel;
  messageBody: string;
  subject?: string | null;
  sendImmediately: boolean;
}

export interface CampaignResponse {
  id: string;
  name: string;
  segmentId: string;
  channel: Channel;
  status: CampaignStatus;
  totalSent: number;
  sentAt: string | null;
  predictedDeliveryRate: number | null;
  predictedOpenRate: number | null;
  predictedClickRate: number | null;
}

export interface CampaignListItem {
  id: string;
  name: string;
  segmentName: string;
  channel: Channel;
  status: CampaignStatus;
  totalSent: number;
  totalDelivered: number;
  totalFailed: number;
  totalOpened: number;
  sentAt: string | null;
  createdAt: string;
}

export interface CampaignListResponse {
  data: CampaignListItem[];
  pagination: PaginationMeta;
}

export interface CampaignDetailInfo {
  id: string;
  name: string;
  segmentId: string;
  segmentName: string;
  channel: Channel;
  messageBody: string;
  subject: string | null;
  status: CampaignStatus;
  totalSent: number;
  totalDelivered: number;
  totalFailed: number;
  totalOpened: number;
  totalRead: number;
  totalClicked: number;
  aiSummary: string | null;
  predictedDeliveryRate: number | null;
  predictedOpenRate: number | null;
  predictedClickRate: number | null;
  sentAt: string | null;
  completedAt: string | null;
}

export interface DeliveryFunnelStage {
  stage: string;
  count: number;
  percentage: number;
}

export interface RecipientLog {
  customerId: string;
  customerName: string;
  customerEmail: string;
  status: CommunicationStatus;
  sentAt: string | null;
  deliveredAt: string | null;
  openedAt: string | null;
  readAt: string | null;
  clickedAt: string | null;
  failureReason: string | null;
}

export interface CampaignDetailResponse {
  campaign: CampaignDetailInfo;
  deliveryFunnel: DeliveryFunnelStage[];
  recipients: RecipientLog[];
}

export interface CampaignPredictRequest {
  segmentId: string;
  channel: Channel;
}

export interface CampaignPredictResponse {
  predictedDeliveryRate: number;
  predictedOpenRate: number;
  predictedClickRate: number;
}
