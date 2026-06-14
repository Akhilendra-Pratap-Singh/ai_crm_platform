"use client";

import { Users } from "lucide-react";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { formatCurrency, formatDate, formatNumber } from "@/lib/utils";
import type { SegmentPreviewResponse } from "@/types/segment";

export function AudiencePreview({
  preview,
  isLoading,
  hasConditions,
}: {
  preview: SegmentPreviewResponse | undefined;
  isLoading: boolean;
  hasConditions: boolean;
}) {
  return (
    <Card className="glass-card">
      <CardHeader className="flex flex-row items-center gap-2">
        <Users className="size-4 text-primary" />
        <CardTitle className="text-sm font-medium">Audience Preview</CardTitle>
      </CardHeader>
      <CardContent className="space-y-3">
        {!hasConditions ? (
          <p className="text-sm text-muted-foreground">Add at least one condition to preview the audience.</p>
        ) : isLoading || !preview ? (
          <>
            <Skeleton className="h-8 w-32" />
            <Skeleton className="h-24 w-full" />
          </>
        ) : (
          <>
            <div className="text-2xl font-semibold">
              {formatNumber(preview.audienceCount)}{" "}
              <span className="text-sm font-normal text-muted-foreground">customers match</span>
            </div>
            {preview.sample.length > 0 ? (
              <div className="space-y-1.5">
                <p className="text-xs font-medium text-muted-foreground">Sample customers</p>
                {preview.sample.map((customer) => (
                  <div
                    key={customer.id}
                    className="flex items-center justify-between rounded-md bg-muted/40 px-2 py-1.5 text-sm"
                  >
                    <span className="font-medium">{customer.name}</span>
                    <span className="text-xs text-muted-foreground">
                      {formatCurrency(customer.totalSpend)} · {customer.city ?? "—"} · {formatDate(customer.lastOrderDate)}
                    </span>
                  </div>
                ))}
              </div>
            ) : null}
          </>
        )}
      </CardContent>
    </Card>
  );
}
