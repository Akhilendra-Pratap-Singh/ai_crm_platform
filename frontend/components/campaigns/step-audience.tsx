"use client";

import { Users } from "lucide-react";

import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Skeleton } from "@/components/ui/skeleton";
import { cn, formatNumber } from "@/lib/utils";
import { useSegments } from "@/hooks/use-segments";

export function StepAudience({
  name,
  onNameChange,
  goal,
  onGoalChange,
  segmentId,
  onSegmentChange,
}: {
  name: string;
  onNameChange: (value: string) => void;
  goal: string;
  onGoalChange: (value: string) => void;
  segmentId: string;
  onSegmentChange: (value: string) => void;
}) {
  const { data, isLoading } = useSegments();

  return (
    <div className="space-y-4">
      <div className="space-y-1.5">
        <Label htmlFor="campaign-name">Campaign name</Label>
        <Input
          id="campaign-name"
          placeholder="e.g. Diwali Loyalty Offer"
          value={name}
          onChange={(e) => onNameChange(e.target.value)}
        />
      </div>

      <div className="space-y-1.5">
        <Label htmlFor="campaign-goal">Goal (optional, helps AI suggestions)</Label>
        <Textarea
          id="campaign-goal"
          placeholder="e.g. Win back customers who haven't ordered in 60 days"
          value={goal}
          onChange={(e) => onGoalChange(e.target.value)}
        />
      </div>

      <div className="space-y-1.5">
        <Label>Audience segment</Label>
        {isLoading || !data ? (
          <div className="grid gap-2 sm:grid-cols-2">
            {Array.from({ length: 4 }).map((_, i) => (
              <Skeleton key={i} className="h-20 rounded-xl" />
            ))}
          </div>
        ) : data.data.length === 0 ? (
          <p className="text-sm text-muted-foreground">No segments available. Create one first.</p>
        ) : (
          <div className="grid gap-2 sm:grid-cols-2">
            {data.data.map((segment) => (
              <Card
                key={segment.id}
                onClick={() => onSegmentChange(segment.id)}
                className={cn(
                  "glass-card cursor-pointer transition-colors hover:border-primary/40",
                  segmentId === segment.id && "border-primary bg-primary/5"
                )}
              >
                <CardContent className="space-y-1 p-3">
                  <p className="font-medium leading-tight">{segment.name}</p>
                  <p className="inline-flex items-center gap-1 text-xs text-muted-foreground">
                    <Users className="size-3" />
                    {formatNumber(segment.audienceCount)} customers
                  </p>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
