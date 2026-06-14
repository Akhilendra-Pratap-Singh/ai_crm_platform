"use client";

import { LayoutDashboard, Users, ListFilter, Megaphone, Sparkles } from "lucide-react";

import { NavItem } from "@/components/layout/nav-item";

const NAV = [
  { href: "/", label: "Dashboard", icon: LayoutDashboard },
  { href: "/customers", label: "Customers", icon: Users },
  { href: "/segments", label: "Segments", icon: ListFilter },
  { href: "/campaigns", label: "Campaigns", icon: Megaphone },
];

export function Sidebar() {
  return (
    <aside className="hidden w-60 shrink-0 flex-col border-r border-border bg-sidebar px-3 py-4 md:flex">
      <div className="flex items-center gap-2 px-3 py-2">
        <div className="flex size-8 items-center justify-center rounded-lg bg-primary text-primary-foreground">
          <Sparkles className="size-4" />
        </div>
        <span className="text-lg font-semibold tracking-tight">Reach</span>
      </div>

      <nav className="mt-6 flex flex-col gap-1">
        {NAV.map((item) => (
          <NavItem key={item.href} href={item.href} label={item.label} icon={item.icon} />
        ))}
      </nav>

      <div className="mt-auto rounded-lg border border-border/60 bg-card/60 p-3 text-xs text-muted-foreground">
        <p className="font-medium text-foreground">GlowUp Beauty</p>
        <p className="mt-1">AI Copilot CRM</p>
      </div>
    </aside>
  );
}
