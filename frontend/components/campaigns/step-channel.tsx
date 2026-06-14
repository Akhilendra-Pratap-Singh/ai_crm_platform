"use client";

import { useState } from "react";
import { Sparkles } from "lucide-react";

import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { CHANNELS } from "@/lib/constants";
import { useRecommendChannel } from "@/hooks/use-ai";
import type { Channel } from "@/types/campaign";

export function StepChannel({
  channel,
  onChannelChange,
  segmentId,
  goal,
}: {
  channel: Channel;
  onChannelChange: (channel: Channel) => void;
  segmentId: string;
  goal: string;
}) {
  const [recommendation, setRecommendation] = useState<{ channel: Channel; reasoning: string } | null>(null);
  const recommendChannel = useRecommendChannel();

  function handleRecommend() {
    recommendChannel.mutate(
      { segmentId, goal: goal || undefined },
      {
        onSuccess: (res) => setRecommendation({ channel: res.recommendedChannel, reasoning: res.reasoning }),
      }
    );
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <p className="text-sm text-muted-foreground">Choose how you want to reach this audience.</p>
        <Button variant="secondary" size="sm" onClick={handleRecommend} disabled={recommendChannel.isPending}>
          <Sparkles className="size-4" />
          {recommendChannel.isPending ? "Thinking…" : "Ask AI to recommend"}
        </Button>
      </div>

      <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-4">
        {CHANNELS.map((option) => (
          <Card
            key={option.value}
            onClick={() => onChannelChange(option.value)}
            className={cn(
              "glass-card cursor-pointer text-center transition-colors hover:border-primary/40",
              channel === option.value && "border-primary bg-primary/5"
            )}
          >
            <CardContent className="space-y-1 p-4">
              <p className="text-2xl">{option.emoji}</p>
              <p className="font-medium">{option.label}</p>
            </CardContent>
          </Card>
        ))}
      </div>

      {recommendation ? (
        <Card className="glass-card border-brand-teal/30">
          <CardContent className="flex items-start gap-2 p-3 text-sm">
            <Sparkles className="mt-0.5 size-4 text-brand-teal" />
            <div>
              <p>
                AI recommends <span className="font-medium">{recommendation.channel.toUpperCase()}</span>:{" "}
                {recommendation.reasoning}
              </p>
              {recommendation.channel !== channel ? (
                <Button
                  size="sm"
                  variant="link"
                  className="h-auto p-0"
                  onClick={() => onChannelChange(recommendation.channel)}
                >
                  Use this channel
                </Button>
              ) : null}
            </div>
          </CardContent>
        </Card>
      ) : null}
    </div>
  );
}
