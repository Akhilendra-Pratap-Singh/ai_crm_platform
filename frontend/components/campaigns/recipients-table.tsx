"use client";

import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { COMMUNICATION_STATUS_LABELS } from "@/lib/constants";
import { formatDateTime } from "@/lib/utils";
import type { CommunicationStatus, RecipientLog } from "@/types/campaign";

const STATUS_VARIANT: Record<CommunicationStatus, "default" | "secondary" | "destructive" | "outline"> = {
  pending: "outline",
  sent: "secondary",
  delivered: "secondary",
  opened: "default",
  read: "default",
  clicked: "default",
  failed: "destructive",
};

export function RecipientsTable({ recipients }: { recipients: RecipientLog[] }) {
  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead>Customer</TableHead>
          <TableHead>Status</TableHead>
          <TableHead>Sent</TableHead>
          <TableHead>Delivered</TableHead>
          <TableHead>Opened</TableHead>
          <TableHead>Failure reason</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {recipients.length === 0 ? (
          <TableRow>
            <TableCell colSpan={6} className="h-24 text-center text-muted-foreground">
              No recipients yet.
            </TableCell>
          </TableRow>
        ) : (
          recipients.map((recipient) => (
            <TableRow key={recipient.customerId}>
              <TableCell>
                <div className="flex flex-col">
                  <span className="font-medium">{recipient.customerName}</span>
                  <span className="text-xs text-muted-foreground">{recipient.customerEmail}</span>
                </div>
              </TableCell>
              <TableCell>
                <Badge variant={STATUS_VARIANT[recipient.status]}>
                  {COMMUNICATION_STATUS_LABELS[recipient.status]}
                </Badge>
              </TableCell>
              <TableCell>{formatDateTime(recipient.sentAt)}</TableCell>
              <TableCell>{formatDateTime(recipient.deliveredAt)}</TableCell>
              <TableCell>{formatDateTime(recipient.openedAt)}</TableCell>
              <TableCell className="text-muted-foreground">{recipient.failureReason ?? "—"}</TableCell>
            </TableRow>
          ))
        )}
      </TableBody>
    </Table>
  );
}
