import Link from "next/link";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { CAMPAIGN_STATUS_LABELS, CAMPAIGN_STATUS_VARIANT, CHANNEL_LABELS } from "@/lib/constants";
import { formatDate } from "@/lib/utils";
import type { RecentCampaignSummary } from "@/types/analytics";

export function RecentCampaigns({ campaigns }: { campaigns: RecentCampaignSummary[] }) {
  return (
    <Card className="glass-card">
      <CardHeader>
        <CardTitle className="text-sm font-medium">Recent Campaigns</CardTitle>
      </CardHeader>
      <CardContent className="space-y-2">
        {campaigns.length === 0 ? (
          <p className="text-sm text-muted-foreground">No campaigns yet.</p>
        ) : (
          campaigns.map((campaign) => (
            <Link
              key={campaign.id}
              href={`/campaigns/${campaign.id}`}
              className="flex items-center justify-between rounded-lg px-2 py-2 text-sm transition-colors hover:bg-muted/50"
            >
              <div className="flex flex-col">
                <span className="font-medium">{campaign.name}</span>
                <span className="text-xs text-muted-foreground">
                  {CHANNEL_LABELS[campaign.channel]} · {formatDate(campaign.sentAt)}
                </span>
              </div>
              <Badge variant={CAMPAIGN_STATUS_VARIANT[campaign.status]}>
                {CAMPAIGN_STATUS_LABELS[campaign.status]}
              </Badge>
            </Link>
          ))
        )}
      </CardContent>
    </Card>
  );
}
