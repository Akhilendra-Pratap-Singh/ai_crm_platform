"use client";

import { Suspense, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";

import { Header } from "@/components/layout/header";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { StepIndicator } from "@/components/campaigns/step-indicator";
import { StepAudience } from "@/components/campaigns/step-audience";
import { StepChannel } from "@/components/campaigns/step-channel";
import { StepMessage } from "@/components/campaigns/step-message";
import { StepReview } from "@/components/campaigns/step-review";
import { useCreateCampaign } from "@/hooks/use-campaigns";
import type { Channel, CampaignPredictResponse } from "@/types/campaign";

function NewCampaignContent() {
  const router = useRouter();
  const searchParams = useSearchParams();

  const [step, setStep] = useState(1);
  const [name, setName] = useState("");
  const [goal, setGoal] = useState("");
  const [segmentId, setSegmentId] = useState(searchParams.get("segmentId") ?? "");
  const [channel, setChannel] = useState<Channel>("whatsapp");
  const [subject, setSubject] = useState("");
  const [messageBody, setMessageBody] = useState("");
  const [prediction, setPrediction] = useState<CampaignPredictResponse | null>(null);

  const createCampaign = useCreateCampaign();

  const canProceed =
    (step === 1 && !!name.trim() && !!segmentId) ||
    (step === 2 && !!channel) ||
    (step === 3 && !!messageBody.trim()) ||
    step === 4;

  function handleSend() {
    createCampaign.mutate(
      {
        name: name.trim(),
        segmentId,
        channel,
        messageBody,
        subject: channel === "email" ? subject || null : null,
        sendImmediately: true,
      },
      {
        onSuccess: (campaign) => router.push(`/campaigns/${campaign.id}`),
      }
    );
  }

  return (
    <div className="flex flex-1 flex-col">
      <Header title="New Campaign" description="Create and send a campaign in a few steps." />

      <div className="flex-1 space-y-6 p-4 sm:p-6">
        <StepIndicator current={step} />

        <Card className="glass-card">
          <CardContent className="p-4 sm:p-6">
            {step === 1 ? (
              <StepAudience
                name={name}
                onNameChange={setName}
                goal={goal}
                onGoalChange={setGoal}
                segmentId={segmentId}
                onSegmentChange={setSegmentId}
              />
            ) : null}
            {step === 2 ? (
              <StepChannel channel={channel} onChannelChange={setChannel} segmentId={segmentId} goal={goal} />
            ) : null}
            {step === 3 ? (
              <StepMessage
                channel={channel}
                segmentId={segmentId}
                goal={goal}
                subject={subject}
                onSubjectChange={setSubject}
                messageBody={messageBody}
                onMessageBodyChange={setMessageBody}
              />
            ) : null}
            {step === 4 ? (
              <StepReview
                name={name}
                segmentId={segmentId}
                channel={channel}
                subject={subject}
                messageBody={messageBody}
                prediction={prediction}
                onPrediction={setPrediction}
              />
            ) : null}
          </CardContent>
        </Card>

        {createCampaign.isError ? (
          <p className="text-sm text-destructive">Failed to create campaign. Please try again.</p>
        ) : null}

        <div className="flex justify-between">
          <Button variant="outline" onClick={() => setStep((s) => Math.max(1, s - 1))} disabled={step === 1}>
            Back
          </Button>
          {step < 4 ? (
            <Button onClick={() => setStep((s) => Math.min(4, s + 1))} disabled={!canProceed}>
              Continue
            </Button>
          ) : (
            <Button onClick={handleSend} disabled={createCampaign.isPending}>
              {createCampaign.isPending ? "Sending…" : "Send Campaign"}
            </Button>
          )}
        </div>
      </div>
    </div>
  );
}

export default function NewCampaignPage() {
  return (
    <Suspense>
      <NewCampaignContent />
    </Suspense>
  );
}
