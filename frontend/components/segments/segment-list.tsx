"use client";

import Link from "next/link";
import { Users } from "lucide-react";

import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { formatDate, formatNumber } from "@/lib/utils";
import type { SegmentResponse } from "@/types/segment";

export function SegmentList({ segments }: { segments: SegmentResponse[] }) {
  if (segments.length === 0) {
    return (
      <Card className="glass-card">
        <CardContent className="p-10 text-center text-sm text-muted-foreground">
          No segments yet. Create one to start targeting customers.
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
      {segments.map((segment) => (
        <Link key={segment.id} href={`/segments/${segment.id}`}>
          <Card className="glass-card h-full transition-colors hover:border-primary/40">
            <CardContent className="flex flex-col gap-3 p-4">
              <div className="flex items-start justify-between gap-2">
                <h3 className="font-medium leading-tight">{segment.name}</h3>
                <Badge variant={segment.createdBy === "ai" ? "secondary" : "outline"}>
                  {segment.createdBy === "ai" ? "AI" : "Manual"}
                </Badge>
              </div>
              {segment.description ? (
                <p className="line-clamp-2 text-sm text-muted-foreground">{segment.description}</p>
              ) : null}
              <div className="mt-auto flex items-center justify-between text-sm text-muted-foreground">
                <span className="inline-flex items-center gap-1.5">
                  <Users className="size-3.5" />
                  {formatNumber(segment.audienceCount)} customers
                </span>
                <span>{formatDate(segment.createdAt)}</span>
              </div>
            </CardContent>
          </Card>
        </Link>
      ))}
    </div>
  );
}
