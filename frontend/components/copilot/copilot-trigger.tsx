"use client";

import { Bot } from "lucide-react";

import { Button } from "@/components/ui/button";
import { useCopilotPanel } from "@/components/copilot/copilot-provider";

export function CopilotTrigger() {
  const { open, isOpen } = useCopilotPanel();

  if (isOpen) return null;

  return (
    <Button
      onClick={open}
      size="lg"
      className="fixed bottom-6 right-6 z-40 h-12 gap-2 rounded-full shadow-lg shadow-primary/30"
    >
      <Bot className="size-5" />
      Copilot
    </Button>
  );
}
