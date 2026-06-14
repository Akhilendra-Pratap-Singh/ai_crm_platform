"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { CheckCircle2, Megaphone, Sparkles, Target } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { useCreateSegment } from "@/hooks/use-segments";
import { useCreateCampaign } from "@/hooks/use-campaigns";
import { CHANNEL_LABELS } from "@/lib/constants";
import { formatCurrency, formatDate } from "@/lib/utils";
import type { CopilotAction } from "@/types/copilot";
import type { SegmentRules, SegmentSampleCustomer } from "@/types/segment";
import type { Channel } from "@/types/campaign";

export function CopilotActionCard({ action }: { action: CopilotAction }) {
  switch (action.type) {
    case "segment_preview":
      return <SegmentPreviewCard action={action} />;
    case "segment_created":
      return <SegmentCreatedCard action={action} />;
    case "campaign_draft":
      return <CampaignDraftCard action={action} />;
    case "campaign_created":
      return <CampaignCreatedCard action={action} />;
    case "analytics_summary":
      return <AnalyticsSummaryCard action={action} />;
    default:
      return null;
  }
}

function CardShell({
  icon: Icon,
  title,
  children,
}: {
  icon: React.ComponentType<{ className?: string }>;
  title: string;
  children: React.ReactNode;
}) {
  return (
    <div className="mt-2 rounded-lg border border-border bg-card/80 p-3 text-sm">
      <div className="mb-2 flex items-center gap-2 font-medium text-foreground">
        <Icon className="size-4 text-primary" />
        {title}
      </div>
      {children}
    </div>
  );
}

function SegmentPreviewCard({ action }: { action: CopilotAction }) {
  const data = action.data as { rules: SegmentRules; audienceCount: number; sample?: SegmentSampleCustomer[] };
  const [name, setName] = useState("");
  const [saved, setSaved] = useState<string | null>(null);
  const createSegment = useCreateSegment();

  const handleSave = async () => {
    if (!name.trim()) return;
    const result = await createSegment.mutateAsync({ name: name.trim(), rules: data.rules, createdBy: "ai" });
    setSaved(result.id);
  };

  return (
    <CardShell icon={Target} title={`${data.audienceCount} customers match`}>
      {data.sample && data.sample.length > 0 ? (
        <ul className="mb-3 space-y-1 text-xs text-muted-foreground">
          {data.sample.slice(0, 5).map((c) => (
            <li key={c.id}>
              {c.name} · {formatCurrency(c.totalSpend)} · {formatDate(c.lastOrderDate)}
            </li>
          ))}
        </ul>
      ) : null}
      {saved ? (
        <Badge variant="secondary" className="gap-1">
          <CheckCircle2 className="size-3.5" /> Saved as segment
        </Badge>
      ) : (
        <div className="flex gap-2">
          <Input
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Segment name"
            className="h-8 text-xs"
          />
          <Button size="sm" onClick={handleSave} disabled={!name.trim() || createSegment.isPending}>
            {createSegment.isPending ? "Saving…" : "Save"}
          </Button>
        </div>
      )}
    </CardShell>
  );
}

function SegmentCreatedCard({ action }: { action: CopilotAction }) {
  const data = action.data as { segmentId: string; name: string; audienceCount: number };
  const router = useRouter();
  return (
    <CardShell icon={CheckCircle2} title="Segment saved">
      <p className="mb-3 text-xs text-muted-foreground">
        “{data.name}” · {data.audienceCount} customers
      </p>
      <Button size="sm" variant="outline" onClick={() => router.push(`/segments`)}>
        View segments
      </Button>
    </CardShell>
  );
}

function CampaignDraftCard({ action }: { action: CopilotAction }) {
  const data = action.data as { segmentId: string; channel: Channel; messageBody: string; subject?: string };
  const [name, setName] = useState("");
  const [created, setCreated] = useState<string | null>(null);
  const createCampaign = useCreateCampaign();

  const handleSend = async () => {
    if (!name.trim()) return;
    const result = await createCampaign.mutateAsync({
      name: name.trim(),
      segmentId: data.segmentId,
      channel: data.channel,
      messageBody: data.messageBody,
      subject: data.subject ?? null,
      sendImmediately: true,
    });
    setCreated(result.id);
  };

  return (
    <CardShell icon={Sparkles} title={`Draft message · ${CHANNEL_LABELS[data.channel]}`}>
      {data.subject ? <p className="mb-1 text-xs font-medium">{data.subject}</p> : null}
      <p className="mb-3 whitespace-pre-wrap text-xs text-muted-foreground">{data.messageBody}</p>
      {created ? (
        <Badge variant="secondary" className="gap-1">
          <CheckCircle2 className="size-3.5" /> Campaign created
        </Badge>
      ) : (
        <div className="flex gap-2">
          <Input
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Campaign name"
            className="h-8 text-xs"
          />
          <Button size="sm" onClick={handleSend} disabled={!name.trim() || createCampaign.isPending}>
            {createCampaign.isPending ? "Sending…" : "Send"}
          </Button>
        </div>
      )}
    </CardShell>
  );
}

function CampaignCreatedCard({ action }: { action: CopilotAction }) {
  const data = action.data as { campaignId: string; name: string; totalSent: number };
  const router = useRouter();
  return (
    <CardShell icon={Megaphone} title="Campaign sent">
      <p className="mb-3 text-xs text-muted-foreground">
        “{data.name}” · {data.totalSent} recipients
      </p>
      <Button size="sm" variant="outline" onClick={() => router.push(`/campaigns/${data.campaignId}`)}>
        View campaign
      </Button>
    </CardShell>
  );
}

function AnalyticsSummaryCard({ action }: { action: CopilotAction }) {
  const data = action.data as { campaignId: string; summary: string };
  const router = useRouter();
  return (
    <CardShell icon={Sparkles} title="Performance summary">
      <p className="mb-3 text-xs text-muted-foreground">{data.summary}</p>
      <Button size="sm" variant="outline" onClick={() => router.push(`/campaigns/${data.campaignId}`)}>
        View campaign
      </Button>
    </CardShell>
  );
}
