"use client";

import Link from "next/link";
import { ListFilter, MessageCircle, Plus } from "lucide-react";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { useCopilotPanel } from "@/components/copilot/copilot-provider";

export function QuickActions() {
  const { open } = useCopilotPanel();

  return (
    <Card className="glass-card">
      <CardHeader>
        <CardTitle className="text-sm font-medium">Quick Actions</CardTitle>
      </CardHeader>
      <CardContent className="flex flex-wrap gap-2">
        <Button size="sm" render={<Link href="/campaigns/new" />}>
          <Plus className="size-4" />
          New Campaign
        </Button>
        <Button size="sm" variant="secondary" render={<Link href="/segments/new" />}>
          <ListFilter className="size-4" />
          New Segment
        </Button>
        <Button size="sm" variant="outline" onClick={open}>
          <MessageCircle className="size-4" />
          Open Copilot
        </Button>
      </CardContent>
    </Card>
  );
}
