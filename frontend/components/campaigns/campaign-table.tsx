"use client";

import Link from "next/link";

import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { CAMPAIGN_STATUS_LABELS, CAMPAIGN_STATUS_VARIANT, CHANNEL_LABELS } from "@/lib/constants";
import { formatDate, formatNumber } from "@/lib/utils";
import type { CampaignListItem } from "@/types/campaign";

export function CampaignTable({ campaigns }: { campaigns: CampaignListItem[] }) {
  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead>Campaign</TableHead>
          <TableHead>Segment</TableHead>
          <TableHead>Channel</TableHead>
          <TableHead>Status</TableHead>
          <TableHead className="text-right">Sent</TableHead>
          <TableHead className="text-right">Delivered</TableHead>
          <TableHead className="text-right">Failed</TableHead>
          <TableHead className="text-right">Opened</TableHead>
          <TableHead>Sent At</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {campaigns.length === 0 ? (
          <TableRow>
            <TableCell colSpan={9} className="h-24 text-center text-muted-foreground">
              No campaigns yet.
            </TableCell>
          </TableRow>
        ) : (
          campaigns.map((campaign) => (
            <TableRow key={campaign.id} className="cursor-pointer">
              <TableCell>
                <Link href={`/campaigns/${campaign.id}`} className="font-medium text-foreground hover:underline">
                  {campaign.name}
                </Link>
              </TableCell>
              <TableCell className="text-muted-foreground">{campaign.segmentName}</TableCell>
              <TableCell>{CHANNEL_LABELS[campaign.channel]}</TableCell>
              <TableCell>
                <Badge variant={CAMPAIGN_STATUS_VARIANT[campaign.status]}>
                  {CAMPAIGN_STATUS_LABELS[campaign.status]}
                </Badge>
              </TableCell>
              <TableCell className="text-right">{formatNumber(campaign.totalSent)}</TableCell>
              <TableCell className="text-right">{formatNumber(campaign.totalDelivered)}</TableCell>
              <TableCell className="text-right">{formatNumber(campaign.totalFailed)}</TableCell>
              <TableCell className="text-right">{formatNumber(campaign.totalOpened)}</TableCell>
              <TableCell>{formatDate(campaign.sentAt)}</TableCell>
            </TableRow>
          ))
        )}
      </TableBody>
    </Table>
  );
}
