"use client";

import { Search } from "lucide-react";

import { Input } from "@/components/ui/input";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { CHURN_RISK_LABELS } from "@/lib/constants";
import type { ChurnRisk } from "@/types/customer";

export function CustomerFilters({
  search,
  onSearchChange,
  churnRisk,
  onChurnRiskChange,
}: {
  search: string;
  onSearchChange: (value: string) => void;
  churnRisk: ChurnRisk | "all";
  onChurnRiskChange: (value: ChurnRisk | "all") => void;
}) {
  return (
    <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
      <div className="relative flex-1 sm:max-w-sm">
        <Search className="pointer-events-none absolute left-2.5 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />
        <Input
          placeholder="Search by name or email…"
          value={search}
          onChange={(e) => onSearchChange(e.target.value)}
          className="pl-8"
        />
      </div>
      <Select
        value={churnRisk}
        onValueChange={(value) => onChurnRiskChange(value as ChurnRisk | "all")}
      >
        <SelectTrigger className="w-full sm:w-44">
          <SelectValue placeholder="Churn risk" />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="all">All churn risk</SelectItem>
          {Object.entries(CHURN_RISK_LABELS).map(([value, label]) => (
            <SelectItem key={value} value={value}>
              {label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    </div>
  );
}
