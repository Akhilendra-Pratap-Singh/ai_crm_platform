import type { Channel, CampaignStatus } from "./campaign";

export interface ChurnDistribution {
  low: number;
  medium: number;
  high: number;
}

export interface RecentCampaignSummary {
  id: string;
  name: string;
  channel: Channel;
  status: CampaignStatus;
  sentAt: string | null;
}

export interface DashboardStatsResponse {
  totalCustomers: number;
  totalOrders: number;
  averageOrderValue: number;
  totalCampaigns: number;
  totalRevenue: number;
  churnDistribution: ChurnDistribution;
  recentCampaigns: RecentCampaignSummary[];
  aiInsight: string;
}
