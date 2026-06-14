"use client";

import { useParams } from "next/navigation";
import type { LucideIcon } from "lucide-react";
import { Mail, MapPin, Phone, ShoppingBag, TrendingUp, Wallet } from "lucide-react";

import { Header } from "@/components/layout/header";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import { Skeleton } from "@/components/ui/skeleton";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { useCustomer } from "@/hooks/use-customers";
import { CHANNEL_LABELS, CHURN_RISK_COLORS, CHURN_RISK_LABELS, COMMUNICATION_STATUS_LABELS } from "@/lib/constants";
import { formatCurrency, formatDate, formatDateTime, formatNumber, initials } from "@/lib/utils";

export default function CustomerDetailPage() {
  const params = useParams<{ id: string }>();
  const { data, isLoading, isError } = useCustomer(params.id);

  if (isLoading || !data) {
    return (
      <div className="flex flex-1 flex-col">
        <Header title="Customer" />
        <div className="flex-1 space-y-4 p-4 sm:p-6">
          <Skeleton className="h-32 rounded-xl" />
          <Skeleton className="h-64 rounded-xl" />
        </div>
      </div>
    );
  }

  if (isError) {
    return (
      <div className="flex flex-1 flex-col">
        <Header title="Customer" />
        <div className="flex-1 p-4 sm:p-6">
          <p className="text-sm text-destructive">Failed to load customer.</p>
        </div>
      </div>
    );
  }

  const { customer, orders, communications } = data;

  return (
    <div className="flex flex-1 flex-col">
      <Header title={customer.name} description={customer.email} />

      <div className="flex-1 space-y-4 p-4 sm:p-6">
        <Card className="glass-card">
          <CardContent className="flex flex-col gap-4 p-4 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex items-center gap-4">
              <Avatar size="lg">
                <AvatarFallback>{initials(customer.name)}</AvatarFallback>
              </Avatar>
              <div className="space-y-1">
                <h2 className="text-lg font-semibold">{customer.name}</h2>
                <div className="flex flex-wrap items-center gap-3 text-sm text-muted-foreground">
                  <span className="inline-flex items-center gap-1">
                    <Mail className="size-3.5" /> {customer.email}
                  </span>
                  {customer.phone ? (
                    <span className="inline-flex items-center gap-1">
                      <Phone className="size-3.5" /> {customer.phone}
                    </span>
                  ) : null}
                  {customer.city ? (
                    <span className="inline-flex items-center gap-1">
                      <MapPin className="size-3.5" /> {customer.city}
                    </span>
                  ) : null}
                </div>
              </div>
            </div>
            <Badge variant="outline" className={CHURN_RISK_COLORS[customer.churnRisk]}>
              {CHURN_RISK_LABELS[customer.churnRisk]} churn risk
            </Badge>
          </CardContent>
        </Card>

        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <StatTile icon={Wallet} label="Total Spend" value={formatCurrency(customer.totalSpend)} />
          <StatTile icon={ShoppingBag} label="Orders" value={formatNumber(customer.orderCount)} />
          <StatTile icon={TrendingUp} label="Avg Order Value" value={formatCurrency(customer.avgOrderValue)} />
          <StatTile icon={TrendingUp} label="Health Score" value={String(customer.healthScore)} />
        </div>

        <Card className="glass-card">
          <CardHeader>
            <CardTitle className="text-sm font-medium">Activity</CardTitle>
          </CardHeader>
          <CardContent>
            <Tabs defaultValue="orders">
              <TabsList>
                <TabsTrigger value="orders">Orders ({orders.length})</TabsTrigger>
                <TabsTrigger value="communications">Communications ({communications.length})</TabsTrigger>
              </TabsList>
              <TabsContent value="orders" className="mt-4">
                {orders.length === 0 ? (
                  <p className="py-6 text-center text-sm text-muted-foreground">No orders yet.</p>
                ) : (
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>Date</TableHead>
                        <TableHead>Items</TableHead>
                        <TableHead className="text-right">Total</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {orders.map((order) => (
                        <TableRow key={order.id}>
                          <TableCell>{formatDate(order.orderDate)}</TableCell>
                          <TableCell className="text-muted-foreground">
                            {order.items.map((item) => `${item.name} x${item.qty}`).join(", ")}
                          </TableCell>
                          <TableCell className="text-right">{formatCurrency(order.totalAmount)}</TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                )}
              </TabsContent>
              <TabsContent value="communications" className="mt-4">
                {communications.length === 0 ? (
                  <p className="py-6 text-center text-sm text-muted-foreground">No communications yet.</p>
                ) : (
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>Campaign</TableHead>
                        <TableHead>Channel</TableHead>
                        <TableHead>Status</TableHead>
                        <TableHead>Sent</TableHead>
                        <TableHead>Delivered</TableHead>
                        <TableHead>Opened</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {communications.map((comm) => (
                        <TableRow key={comm.id}>
                          <TableCell className="font-medium">{comm.campaignName}</TableCell>
                          <TableCell>{CHANNEL_LABELS[comm.channel as keyof typeof CHANNEL_LABELS] ?? comm.channel}</TableCell>
                          <TableCell>
                            <Badge variant="outline">
                              {COMMUNICATION_STATUS_LABELS[comm.status as keyof typeof COMMUNICATION_STATUS_LABELS] ?? comm.status}
                            </Badge>
                          </TableCell>
                          <TableCell>{formatDateTime(comm.sentAt)}</TableCell>
                          <TableCell>{formatDateTime(comm.deliveredAt)}</TableCell>
                          <TableCell>{formatDateTime(comm.openedAt)}</TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                )}
              </TabsContent>
            </Tabs>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

function StatTile({
  icon: Icon,
  label,
  value,
}: {
  icon: LucideIcon;
  label: string;
  value: string;
}) {
  return (
    <Card className="glass-card">
      <CardContent className="flex items-center gap-3 p-4">
        <div className="flex size-9 items-center justify-center rounded-lg bg-primary/10">
          <Icon className="size-4 text-primary" />
        </div>
        <div>
          <p className="text-xs text-muted-foreground">{label}</p>
          <p className="text-lg font-semibold">{value}</p>
        </div>
      </CardContent>
    </Card>
  );
}
