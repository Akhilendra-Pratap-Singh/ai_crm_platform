"use client";

import { useParams } from "next/navigation";
import { Mail, Sparkles } from "lucide-react";

import { Header } from "@/components/layout/header";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { DeliveryFunnelChart } from "@/components/campaigns/delivery-funnel-chart";
import { RecipientsTable } from "@/components/campaigns/recipients-table";
import { useCampaign } from "@/hooks/use-campaigns";
import { CAMPAIGN_STATUS_LABELS, CAMPAIGN_STATUS_VARIANT, CHANNEL_LABELS } from "@/lib/constants";
import { formatDateTime, formatNumber, formatPercent } from "@/lib/utils";

export default function CampaignDetailPage() {
  const params = useParams<{ id: string }>();
  const { data, isLoading, isError } = useCampaign(params.id);

  if (isLoading || !data) {
    return (
      <div className="flex flex-1 flex-col">
        <Header title="Campaign" />
        <div className="flex-1 space-y-4 p-4 sm:p-6">
          <Skeleton className="h-32 rounded-xl" />
          <Skeleton className="h-64 rounded-xl" />
        </div>
      </div>
    );
  }

  if (isError) {
    return (
      <div className="flex flex-1 flex-col">
        <Header title="Campaign" />
        <div className="flex-1 p-4 sm:p-6">
          <p className="text-sm text-destructive">Failed to load campaign.</p>
        </div>
      </div>
    );
  }

  const { campaign, deliveryFunnel, recipients } = data;

  return (
    <div className="flex flex-1 flex-col">
      <Header
        title={campaign.name}
        description={`${campaign.segmentName} · ${CHANNEL_LABELS[campaign.channel]}`}
        actions={<Badge variant={CAMPAIGN_STATUS_VARIANT[campaign.status]}>{CAMPAIGN_STATUS_LABELS[campaign.status]}</Badge>}
      />

      <div className="flex-1 space-y-4 p-4 sm:p-6">
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <StatTile label="Sent" value={formatNumber(campaign.totalSent)} />
          <StatTile label="Delivered" value={formatNumber(campaign.totalDelivered)} />
          <StatTile label="Opened" value={formatNumber(campaign.totalOpened)} />
          <StatTile label="Clicked" value={formatNumber(campaign.totalClicked)} />
        </div>

        {campaign.predictedDeliveryRate !== null ? (
          <Card className="glass-card">
            <CardHeader>
              <CardTitle className="text-sm font-medium">Predicted vs. actual</CardTitle>
            </CardHeader>
            <CardContent className="grid grid-cols-3 gap-3 text-center text-sm">
              <div>
                <p className="text-lg font-semibold">{formatPercent(campaign.predictedDeliveryRate ?? 0)}</p>
                <p className="text-xs text-muted-foreground">Predicted delivery</p>
              </div>
              <div>
                <p className="text-lg font-semibold">{formatPercent(campaign.predictedOpenRate ?? 0)}</p>
                <p className="text-xs text-muted-foreground">Predicted open</p>
              </div>
              <div>
                <p className="text-lg font-semibold">{formatPercent(campaign.predictedClickRate ?? 0)}</p>
                <p className="text-xs text-muted-foreground">Predicted click</p>
              </div>
            </CardContent>
          </Card>
        ) : null}

        {campaign.aiSummary ? (
          <Card className="glass-card border-primary/30">
            <CardHeader className="flex flex-row items-center gap-2">
              <Sparkles className="size-4 text-brand-teal" />
              <CardTitle className="text-sm font-medium">AI Summary</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm leading-relaxed text-foreground/90">{campaign.aiSummary}</p>
            </CardContent>
          </Card>
        ) : null}

        <Card className="glass-card">
          <CardHeader>
            <CardTitle className="text-sm font-medium">Delivery funnel</CardTitle>
          </CardHeader>
          <CardContent>
            <DeliveryFunnelChart stages={deliveryFunnel} />
          </CardContent>
        </Card>

        <Card className="glass-card">
          <CardHeader>
            <CardTitle className="text-sm font-medium">Details</CardTitle>
          </CardHeader>
          <CardContent>
            <Tabs defaultValue="message">
              <TabsList>
                <TabsTrigger value="message">Message</TabsTrigger>
                <TabsTrigger value="recipients">Recipients ({recipients.length})</TabsTrigger>
              </TabsList>
              <TabsContent value="message" className="mt-4 space-y-2">
                {campaign.subject ? (
                  <div className="flex items-center gap-2 border-b border-border/60 pb-2 text-sm font-medium">
                    <Mail className="size-3.5 text-muted-foreground" />
                    {campaign.subject}
                  </div>
                ) : null}
                <p className="whitespace-pre-wrap text-sm text-foreground/90">{campaign.messageBody}</p>
                <div className="flex flex-wrap gap-4 pt-2 text-xs text-muted-foreground">
                  <span>Sent at: {formatDateTime(campaign.sentAt)}</span>
                  <span>Completed at: {formatDateTime(campaign.completedAt)}</span>
                  <span>Failed: {formatNumber(campaign.totalFailed)}</span>
                </div>
              </TabsContent>
              <TabsContent value="recipients" className="mt-4">
                <RecipientsTable recipients={recipients} />
              </TabsContent>
            </Tabs>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

function StatTile({ label, value }: { label: string; value: string }) {
  return (
    <Card className="glass-card">
      <CardContent className="p-4">
        <p className="text-xs text-muted-foreground">{label}</p>
        <p className="text-2xl font-semibold">{value}</p>
      </CardContent>
    </Card>
  );
}
