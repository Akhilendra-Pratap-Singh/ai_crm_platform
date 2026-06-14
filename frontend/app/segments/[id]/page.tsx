"use client";

import { useParams, useRouter } from "next/navigation";
import { Megaphone, Users } from "lucide-react";

import { Header } from "@/components/layout/header";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useSegment } from "@/hooks/use-segments";
import { SEGMENT_FIELD_LABELS, SEGMENT_OPERATOR_LABELS } from "@/lib/constants";
import { formatDate, formatNumber } from "@/lib/utils";
import type { SegmentField, SegmentOperator } from "@/types/segment";

export default function SegmentDetailPage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const { data, isLoading, isError } = useSegment(params.id);

  if (isLoading || !data) {
    return (
      <div className="flex flex-1 flex-col">
        <Header title="Segment" />
        <div className="flex-1 space-y-4 p-4 sm:p-6">
          <Skeleton className="h-32 rounded-xl" />
          <Skeleton className="h-48 rounded-xl" />
        </div>
      </div>
    );
  }

  if (isError) {
    return (
      <div className="flex flex-1 flex-col">
        <Header title="Segment" />
        <div className="flex-1 p-4 sm:p-6">
          <p className="text-sm text-destructive">Failed to load segment.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-1 flex-col">
      <Header
        title={data.name}
        description={data.description ?? undefined}
        actions={
          <Button size="sm" onClick={() => router.push(`/campaigns/new?segmentId=${data.id}`)}>
            <Megaphone className="size-4" />
            Create Campaign
          </Button>
        }
      />

      <div className="flex-1 space-y-4 p-4 sm:p-6">
        <Card className="glass-card">
          <CardContent className="flex items-center justify-between gap-4 p-4">
            <div className="flex items-center gap-3">
              <div className="flex size-9 items-center justify-center rounded-lg bg-primary/10">
                <Users className="size-4 text-primary" />
              </div>
              <div>
                <p className="text-xs text-muted-foreground">Audience size</p>
                <p className="text-lg font-semibold">{formatNumber(data.audienceCount)} customers</p>
              </div>
            </div>
            <div className="flex items-center gap-3 text-sm text-muted-foreground">
              <Badge variant={data.createdBy === "ai" ? "secondary" : "outline"}>
                {data.createdBy === "ai" ? "AI created" : "Manual"}
              </Badge>
              <span>{formatDate(data.createdAt)}</span>
            </div>
          </CardContent>
        </Card>

        <Card className="glass-card">
          <CardHeader>
            <CardTitle className="text-sm font-medium">Rules</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2">
            <p className="text-sm text-muted-foreground">
              Match <span className="font-medium text-foreground">{data.rules.logic === "AND" ? "ALL" : "ANY"}</span>{" "}
              of the following conditions:
            </p>
            <ul className="space-y-1.5">
              {data.rules.conditions.map((condition, i) => (
                <li key={i} className="rounded-lg border border-border/60 bg-muted/30 px-3 py-2 text-sm">
                  <span className="font-medium">{SEGMENT_FIELD_LABELS[condition.field as SegmentField] ?? condition.field}</span>{" "}
                  <span className="text-muted-foreground">
                    {SEGMENT_OPERATOR_LABELS[condition.operator as SegmentOperator] ?? condition.operator}
                  </span>{" "}
                  <span className="font-medium">{String(condition.value)}</span>
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
