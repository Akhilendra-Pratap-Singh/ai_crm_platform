"use client";

import Link from "next/link";
import { ArrowDown, ArrowUp, ArrowUpDown } from "lucide-react";

import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import { CHURN_RISK_LABELS, CHURN_RISK_COLORS } from "@/lib/constants";
import { cn, formatCurrency, formatDate, formatNumber, initials } from "@/lib/utils";
import type { Customer } from "@/types/customer";

const COLUMNS: { key: string; label: string; sortable?: boolean; className?: string }[] = [
  { key: "name", label: "Customer", sortable: true },
  { key: "city", label: "City", sortable: true },
  { key: "totalSpend", label: "Total Spend", sortable: true, className: "text-right" },
  { key: "orderCount", label: "Orders", sortable: true, className: "text-right" },
  { key: "avgOrderValue", label: "Avg Order", sortable: true, className: "text-right" },
  { key: "healthScore", label: "Health", sortable: true, className: "text-right" },
  { key: "churnRisk", label: "Churn Risk", sortable: true },
  { key: "lastOrderDate", label: "Last Order", sortable: true },
];

export function CustomerTable({
  customers,
  sortBy,
  sortOrder,
  onSort,
}: {
  customers: Customer[];
  sortBy: string;
  sortOrder: "asc" | "desc";
  onSort: (field: string) => void;
}) {
  return (
    <Table>
      <TableHeader>
        <TableRow>
          {COLUMNS.map((col) => (
            <TableHead key={col.key} className={col.className}>
              {col.sortable ? (
                <button
                  type="button"
                  onClick={() => onSort(col.key)}
                  className={cn(
                    "inline-flex items-center gap-1 transition-colors hover:text-foreground",
                    sortBy === col.key ? "text-foreground" : "text-muted-foreground"
                  )}
                >
                  {col.label}
                  {sortBy === col.key ? (
                    sortOrder === "asc" ? (
                      <ArrowUp className="size-3" />
                    ) : (
                      <ArrowDown className="size-3" />
                    )
                  ) : (
                    <ArrowUpDown className="size-3 opacity-40" />
                  )}
                </button>
              ) : (
                col.label
              )}
            </TableHead>
          ))}
        </TableRow>
      </TableHeader>
      <TableBody>
        {customers.length === 0 ? (
          <TableRow>
            <TableCell colSpan={COLUMNS.length} className="h-24 text-center text-muted-foreground">
              No customers found.
            </TableCell>
          </TableRow>
        ) : (
          customers.map((customer) => (
            <TableRow key={customer.id} className="cursor-pointer">
              <TableCell>
                <Link href={`/customers/${customer.id}`} className="flex items-center gap-3">
                  <Avatar size="sm">
                    <AvatarFallback>{initials(customer.name)}</AvatarFallback>
                  </Avatar>
                  <div className="flex flex-col">
                    <span className="font-medium text-foreground">{customer.name}</span>
                    <span className="text-xs text-muted-foreground">{customer.email}</span>
                  </div>
                </Link>
              </TableCell>
              <TableCell>{customer.city ?? "—"}</TableCell>
              <TableCell className="text-right">{formatCurrency(customer.totalSpend)}</TableCell>
              <TableCell className="text-right">{formatNumber(customer.orderCount)}</TableCell>
              <TableCell className="text-right">{formatCurrency(customer.avgOrderValue)}</TableCell>
              <TableCell className="text-right">{customer.healthScore}</TableCell>
              <TableCell>
                <Badge variant="outline" className={CHURN_RISK_COLORS[customer.churnRisk]}>
                  {CHURN_RISK_LABELS[customer.churnRisk]}
                </Badge>
              </TableCell>
              <TableCell>{formatDate(customer.lastOrderDate)}</TableCell>
            </TableRow>
          ))
        )}
      </TableBody>
    </Table>
  );
}
