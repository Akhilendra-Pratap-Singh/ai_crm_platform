"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Sparkles } from "lucide-react";

import { Header } from "@/components/layout/header";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { RuleBuilder } from "@/components/segments/rule-builder";
import { AudiencePreview } from "@/components/segments/audience-preview";
import { useCopilotPanel } from "@/components/copilot/copilot-provider";
import { useCreateSegment, useSegmentPreview } from "@/hooks/use-segments";
import type { SegmentRules } from "@/types/segment";

const INITIAL_RULES: SegmentRules = {
  logic: "AND",
  conditions: [{ field: "total_spend", operator: "gt", value: 5000 }],
};

export default function NewSegmentPage() {
  const router = useRouter();
  const { open } = useCopilotPanel();
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [rules, setRules] = useState<SegmentRules>(INITIAL_RULES);

  const hasConditions = rules.conditions.length > 0;
  const { data: preview, isLoading: isPreviewLoading } = useSegmentPreview(hasConditions ? rules : null);
  const createSegment = useCreateSegment();

  function handleSave() {
    if (!name.trim()) return;
    createSegment.mutate(
      { name: name.trim(), description: description.trim() || null, rules, createdBy: "manual" },
      {
        onSuccess: (segment) => router.push(`/segments/${segment.id}`),
      }
    );
  }

  return (
    <div className="flex flex-1 flex-col">
      <Header title="New Segment" description="Define rules to target a group of customers." />

      <div className="flex-1 space-y-4 p-4 sm:p-6">
        <Card className="glass-card border-primary/30">
          <CardContent className="flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex items-start gap-2">
              <Sparkles className="mt-0.5 size-4 text-brand-teal" />
              <p className="text-sm text-foreground/90">
                Prefer describing your audience in plain English? Ask Copilot, e.g.{" "}
                <span className="text-muted-foreground">&ldquo;customers in Mumbai who spent over ₹10,000&rdquo;</span>.
              </p>
            </div>
            <Button size="sm" variant="secondary" onClick={open}>
              Ask Copilot
            </Button>
          </CardContent>
        </Card>

        <div className="grid gap-4 lg:grid-cols-2">
          <div className="space-y-4">
            <Card className="glass-card">
              <CardHeader>
                <CardTitle className="text-sm font-medium">Details</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <div className="space-y-1.5">
                  <Label htmlFor="segment-name">Name</Label>
                  <Input
                    id="segment-name"
                    placeholder="e.g. High-value Mumbai customers"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                  />
                </div>
                <div className="space-y-1.5">
                  <Label htmlFor="segment-description">Description (optional)</Label>
                  <Textarea
                    id="segment-description"
                    placeholder="What is this segment used for?"
                    value={description}
                    onChange={(e) => setDescription(e.target.value)}
                  />
                </div>
              </CardContent>
            </Card>

            <Card className="glass-card">
              <CardHeader>
                <CardTitle className="text-sm font-medium">Rules</CardTitle>
              </CardHeader>
              <CardContent>
                <RuleBuilder rules={rules} onChange={setRules} />
              </CardContent>
            </Card>
          </div>

          <div className="space-y-4">
            <AudiencePreview preview={preview} isLoading={isPreviewLoading} hasConditions={hasConditions} />
          </div>
        </div>

        {createSegment.isError ? (
          <p className="text-sm text-destructive">Failed to create segment. Please try again.</p>
        ) : null}

        <div className="flex justify-end gap-2">
          <Button variant="outline" onClick={() => router.push("/segments")}>
            Cancel
          </Button>
          <Button onClick={handleSave} disabled={!name.trim() || createSegment.isPending}>
            {createSegment.isPending ? "Saving…" : "Save Segment"}
          </Button>
        </div>
      </div>
    </div>
  );
}
