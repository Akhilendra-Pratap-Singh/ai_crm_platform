"use client";

import { useState } from "react";
import Link from "next/link";
import { Plus } from "lucide-react";

import { Header } from "@/components/layout/header";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { CampaignTable } from "@/components/campaigns/campaign-table";
import { PaginationControls } from "@/components/shared/pagination-controls";
import { useCampaigns } from "@/hooks/use-campaigns";
import { CAMPAIGN_STATUS_LABELS } from "@/lib/constants";
import type { CampaignStatus } from "@/types/campaign";

export default function CampaignsPage() {
  const [page, setPage] = useState(1);
  const [status, setStatus] = useState<CampaignStatus | "all">("all");

  const { data, isLoading, isError } = useCampaigns({
    page,
    limit: 20,
    status: status === "all" ? undefined : status,
  });

  return (
    <div className="flex flex-1 flex-col">
      <Header
        title="Campaigns"
        description="Send and track outreach across channels."
        actions={
          <Button size="sm" render={<Link href="/campaigns/new" />}>
            <Plus className="size-4" />
            New Campaign
          </Button>
        }
      />

      <div className="flex-1 space-y-4 p-4 sm:p-6">
        <Select
          value={status}
          onValueChange={(value) => {
            if (!value) return;
            setStatus(value as CampaignStatus | "all");
            setPage(1);
          }}
        >
          <SelectTrigger className="w-full sm:w-44">
            <SelectValue placeholder="Status" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All statuses</SelectItem>
            {Object.entries(CAMPAIGN_STATUS_LABELS).map(([value, label]) => (
              <SelectItem key={value} value={value}>
                {label}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>

        {isError ? <p className="text-sm text-destructive">Failed to load campaigns.</p> : null}

        <Card className="glass-card">
          <CardContent className="p-0">
            {isLoading || !data ? (
              <div className="space-y-2 p-4">
                {Array.from({ length: 8 }).map((_, i) => (
                  <Skeleton key={i} className="h-10 w-full" />
                ))}
              </div>
            ) : (
              <>
                <CampaignTable campaigns={data.data} />
                <PaginationControls meta={data.pagination} onPageChange={setPage} />
              </>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
