"use client";

import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { formatNumber } from "@/lib/utils";
import type { DeliveryFunnelStage } from "@/types/campaign";

const STAGE_LABELS: Record<string, string> = {
  sent: "Sent",
  delivered: "Delivered",
  opened: "Opened",
  read: "Read",
  clicked: "Clicked",
  failed: "Failed",
};

const STAGE_COLORS: Record<string, string> = {
  sent: "var(--color-brand-purple)",
  delivered: "var(--color-brand-teal)",
  opened: "var(--color-brand-success)",
  read: "var(--color-brand-success)",
  clicked: "var(--color-brand-success)",
  failed: "var(--color-brand-danger)",
};

export function DeliveryFunnelChart({ stages }: { stages: DeliveryFunnelStage[] }) {
  const data = stages.map((stage) => ({
    ...stage,
    label: STAGE_LABELS[stage.stage] ?? stage.stage,
  }));

  return (
    <div className="h-64 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" vertical={false} />
          <XAxis dataKey="label" stroke="var(--muted-foreground)" fontSize={12} tickLine={false} axisLine={false} />
          <YAxis stroke="var(--muted-foreground)" fontSize={12} tickLine={false} axisLine={false} />
          <Tooltip
            contentStyle={{
              background: "var(--popover)",
              border: "1px solid var(--border)",
              borderRadius: "var(--radius)",
              fontSize: 12,
            }}
            formatter={(value, _name, item) => [
              `${formatNumber(Number(value))} (${item.payload.percentage.toFixed(1)}%)`,
              STAGE_LABELS[item.payload.stage] ?? item.payload.stage,
            ]}
          />
          <Bar dataKey="count" radius={[6, 6, 0, 0]}>
            {data.map((entry) => (
              <Cell key={entry.stage} fill={STAGE_COLORS[entry.stage] ?? "var(--color-brand-purple)"} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
