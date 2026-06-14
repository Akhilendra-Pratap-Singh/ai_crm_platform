"use client";

import { useEffect } from "react";
import { Mail, Megaphone, Users } from "lucide-react";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { CHANNEL_LABELS } from "@/lib/constants";
import { formatNumber, formatPercent } from "@/lib/utils";
import { useSegment } from "@/hooks/use-segments";
import { usePredictCampaign } from "@/hooks/use-campaigns";
import type { Channel } from "@/types/campaign";

export function StepReview({
  name,
  segmentId,
  channel,
  subject,
  messageBody,
  prediction,
  onPrediction,
}: {
  name: string;
  segmentId: string;
  channel: Channel;
  subject: string;
  messageBody: string;
  prediction: { predictedDeliveryRate: number; predictedOpenRate: number; predictedClickRate: number } | null;
  onPrediction: (prediction: { predictedDeliveryRate: number; predictedOpenRate: number; predictedClickRate: number }) => void;
}) {
  const { data: segment, isLoading: isSegmentLoading } = useSegment(segmentId);
  const predictCampaign = usePredictCampaign();

  useEffect(() => {
    if (!segmentId || !channel) return;
    predictCampaign.mutate({ segmentId, channel }, { onSuccess: onPrediction });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [segmentId, channel]);

  return (
    <div className="space-y-4">
      <Card className="glass-card">
        <CardHeader>
          <CardTitle className="text-sm font-medium">Summary</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3 text-sm">
          <div className="flex items-center justify-between">
            <span className="text-muted-foreground">Campaign name</span>
            <span className="font-medium">{name || "Untitled campaign"}</span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-muted-foreground">Audience</span>
            <span className="inline-flex items-center gap-1.5 font-medium">
              <Users className="size-3.5" />
              {isSegmentLoading || !segment ? "…" : `${segment.name} (${formatNumber(segment.audienceCount)})`}
            </span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-muted-foreground">Channel</span>
            <Badge variant="outline">{CHANNEL_LABELS[channel]}</Badge>
          </div>
        </CardContent>
      </Card>

      <Card className="glass-card">
        <CardHeader>
          <CardTitle className="text-sm font-medium">Message preview</CardTitle>
        </CardHeader>
        <CardContent className="space-y-2">
          {channel === "email" && subject ? (
            <div className="flex items-center gap-2 border-b border-border/60 pb-2 text-sm font-medium">
              <Mail className="size-3.5 text-muted-foreground" />
              {subject}
            </div>
          ) : null}
          <p className="whitespace-pre-wrap text-sm text-foreground/90">{messageBody || "No message yet."}</p>
        </CardContent>
      </Card>

      <Card className="glass-card border-primary/30">
        <CardHeader className="flex flex-row items-center gap-2">
          <Megaphone className="size-4 text-primary" />
          <CardTitle className="text-sm font-medium">AI predicted performance</CardTitle>
        </CardHeader>
        <CardContent>
          {predictCampaign.isPending || !prediction ? (
            <div className="grid grid-cols-3 gap-3">
              {Array.from({ length: 3 }).map((_, i) => (
                <Skeleton key={i} className="h-14 rounded-lg" />
              ))}
            </div>
          ) : (
            <div className="grid grid-cols-3 gap-3 text-center">
              <div>
                <p className="text-lg font-semibold">{formatPercent(prediction.predictedDeliveryRate)}</p>
                <p className="text-xs text-muted-foreground">Delivery rate</p>
              </div>
              <div>
                <p className="text-lg font-semibold">{formatPercent(prediction.predictedOpenRate)}</p>
                <p className="text-xs text-muted-foreground">Open rate</p>
              </div>
              <div>
                <p className="text-lg font-semibold">{formatPercent(prediction.predictedClickRate)}</p>
                <p className="text-xs text-muted-foreground">Click rate</p>
              </div>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
