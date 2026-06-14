"use client";

import { Sparkles } from "lucide-react";

import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { MESSAGE_BODY_MAX_LENGTH } from "@/lib/constants";
import { useSegment } from "@/hooks/use-segments";
import { useDraftMessage } from "@/hooks/use-ai";
import type { Channel } from "@/types/campaign";
import type { DraftMessageVariant } from "@/types/copilot";

export function StepMessage({
  channel,
  segmentId,
  goal,
  subject,
  onSubjectChange,
  messageBody,
  onMessageBodyChange,
}: {
  channel: Channel;
  segmentId: string;
  goal: string;
  subject: string;
  onSubjectChange: (value: string) => void;
  messageBody: string;
  onMessageBodyChange: (value: string) => void;
}) {
  const { data: segment } = useSegment(segmentId);
  const draftMessage = useDraftMessage();

  const maxLength = MESSAGE_BODY_MAX_LENGTH[channel];
  const remaining = maxLength - messageBody.length;

  function generate(variant: DraftMessageVariant) {
    draftMessage.mutate(
      {
        channel,
        goal: goal || "Engage the selected audience with a relevant offer.",
        segmentContext: segment?.description ?? segment?.name ?? "All customers",
        variant,
        existingMessage: messageBody || null,
      },
      {
        onSuccess: (res) => {
          onMessageBodyChange(res.messageBody);
          if (res.subject !== undefined && res.subject !== null) {
            onSubjectChange(res.subject);
          }
        },
      }
    );
  }

  return (
    <div className="space-y-4">
      {channel === "email" ? (
        <div className="space-y-1.5">
          <Label htmlFor="campaign-subject">Subject</Label>
          <Input
            id="campaign-subject"
            placeholder="e.g. A little something for you 🎁"
            value={subject}
            onChange={(e) => onSubjectChange(e.target.value)}
          />
        </div>
      ) : null}

      <div className="space-y-1.5">
        <div className="flex items-center justify-between">
          <Label htmlFor="campaign-message">Message</Label>
          <span className={cn("text-xs text-muted-foreground", remaining < 0 && "text-destructive")}>
            {messageBody.length} / {maxLength}
          </span>
        </div>
        <Textarea
          id="campaign-message"
          placeholder="Write your message…"
          className="min-h-32"
          value={messageBody}
          onChange={(e) => onMessageBodyChange(e.target.value)}
        />
      </div>

      <div className="flex flex-wrap gap-2">
        <Button variant="secondary" size="sm" onClick={() => generate("draft")} disabled={draftMessage.isPending}>
          <Sparkles className="size-4" />
          {draftMessage.isPending ? "Generating…" : messageBody ? "Regenerate with AI" : "Draft with AI"}
        </Button>
        {messageBody ? (
          <>
            <Button variant="outline" size="sm" onClick={() => generate("shorter")} disabled={draftMessage.isPending}>
              Make shorter
            </Button>
            <Button variant="outline" size="sm" onClick={() => generate("more_casual")} disabled={draftMessage.isPending}>
              More casual
            </Button>
            <Button variant="outline" size="sm" onClick={() => generate("rewrite")} disabled={draftMessage.isPending}>
              Rewrite
            </Button>
          </>
        ) : null}
      </div>
    </div>
  );
}
