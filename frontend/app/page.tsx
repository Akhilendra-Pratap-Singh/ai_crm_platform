"use client";

import { Users, ShoppingCart, Wallet, Megaphone } from "lucide-react";

import { Header } from "@/components/layout/header";
import { StatCard } from "@/components/dashboard/stat-card";
import { AiInsightCard } from "@/components/dashboard/ai-insight-card";
import { RecentCampaigns } from "@/components/dashboard/recent-campaigns";
import { QuickActions } from "@/components/dashboard/quick-actions";
import { Skeleton } from "@/components/ui/skeleton";
import { useDashboard } from "@/hooks/use-analytics";
import { formatCurrency, formatNumber } from "@/lib/utils";

export default function DashboardPage() {
  const { data, isLoading, isError } = useDashboard();

  return (
    <div className="flex flex-1 flex-col">
      <Header title="Dashboard" description="Overview of your customers, orders, and campaigns." />

      <div className="flex-1 space-y-6 p-4 sm:p-6">
        {isError ? <p className="text-sm text-destructive">Failed to load dashboard data.</p> : null}

        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {isLoading || !data ? (
            Array.from({ length: 4 }).map((_, i) => <Skeleton key={i} className="h-28 rounded-xl" />)
          ) : (
            <>
              <StatCard label="Customers" value={formatNumber(data.totalCustomers)} icon={Users} />
              <StatCard label="Orders" value={formatNumber(data.totalOrders)} icon={ShoppingCart} />
              <StatCard label="Avg. Order Value" value={formatCurrency(data.averageOrderValue)} icon={Wallet} />
              <StatCard label="Campaigns" value={formatNumber(data.totalCampaigns)} icon={Megaphone} />
            </>
          )}
        </div>

        <div className="grid gap-4 lg:grid-cols-2">
          {isLoading || !data ? (
            <>
              <Skeleton className="h-48 rounded-xl" />
              <Skeleton className="h-48 rounded-xl" />
            </>
          ) : (
            <>
              <AiInsightCard insight={data.aiInsight} />
              <RecentCampaigns campaigns={data.recentCampaigns} />
            </>
          )}
        </div>

        <QuickActions />
      </div>
    </div>
  );
}
