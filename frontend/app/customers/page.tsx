"use client";

import { useState } from "react";

import { Header } from "@/components/layout/header";
import { Card, CardContent } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { CustomerFilters } from "@/components/customers/customer-filters";
import { CustomerTable } from "@/components/customers/customer-table";
import { PaginationControls } from "@/components/shared/pagination-controls";
import { useCustomers } from "@/hooks/use-customers";
import { useDebounce } from "@/hooks/use-debounce";
import type { ChurnRisk } from "@/types/customer";

export default function CustomersPage() {
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState("");
  const [churnRisk, setChurnRisk] = useState<ChurnRisk | "all">("all");
  const [sortBy, setSortBy] = useState("totalSpend");
  const [sortOrder, setSortOrder] = useState<"asc" | "desc">("desc");

  const debouncedSearch = useDebounce(search);

  const { data, isLoading, isError } = useCustomers({
    page,
    limit: 20,
    search: debouncedSearch || undefined,
    sortBy,
    sortOrder,
    churnRisk: churnRisk === "all" ? undefined : churnRisk,
  });

  function handleSort(field: string) {
    if (sortBy === field) {
      setSortOrder((prev) => (prev === "asc" ? "desc" : "asc"));
    } else {
      setSortBy(field);
      setSortOrder("desc");
    }
    setPage(1);
  }

  function handleSearchChange(value: string) {
    setSearch(value);
    setPage(1);
  }

  function handleChurnRiskChange(value: ChurnRisk | "all") {
    setChurnRisk(value);
    setPage(1);
  }

  return (
    <div className="flex flex-1 flex-col">
      <Header title="Customers" description="Browse and analyze your customer base." />

      <div className="flex-1 space-y-4 p-4 sm:p-6">
        <CustomerFilters
          search={search}
          onSearchChange={handleSearchChange}
          churnRisk={churnRisk}
          onChurnRiskChange={handleChurnRiskChange}
        />

        {isError ? <p className="text-sm text-destructive">Failed to load customers.</p> : null}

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
                <CustomerTable
                  customers={data.data}
                  sortBy={sortBy}
                  sortOrder={sortOrder}
                  onSort={handleSort}
                />
                <PaginationControls meta={data.pagination} onPageChange={setPage} />
              </>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
