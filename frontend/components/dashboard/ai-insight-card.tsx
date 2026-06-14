"use client";

import { Lightbulb } from "lucide-react";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { useCopilotPanel } from "@/components/copilot/copilot-provider";

export function AiInsightCard({ insight }: { insight: string }) {
  const { open } = useCopilotPanel();

  return (
    <Card className="glass-card border-primary/30">
      <CardHeader className="flex flex-row items-center gap-2">
        <Lightbulb className="size-4 text-brand-warning" />
        <CardTitle className="text-sm font-medium">AI Insight</CardTitle>
      </CardHeader>
      <CardContent>
        <p className="text-sm leading-relaxed text-foreground/90">{insight}</p>
        <Button size="sm" variant="secondary" className="mt-3" onClick={open}>
          Ask Copilot about this
        </Button>
      </CardContent>
    </Card>
  );
}
