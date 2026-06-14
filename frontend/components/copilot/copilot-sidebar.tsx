"use client";

import { useEffect, useRef } from "react";
import { Bot, Loader2 } from "lucide-react";

import { Sheet, SheetContent, SheetHeader, SheetTitle } from "@/components/ui/sheet";
import { useCopilotPanel } from "@/components/copilot/copilot-provider";
import { CopilotMessage } from "@/components/copilot/copilot-message";
import { CopilotInput } from "@/components/copilot/copilot-input";
import { useCopilot } from "@/hooks/use-copilot";

export function CopilotSidebar() {
  const { isOpen, close } = useCopilotPanel();
  const { messages, sendMessage, isLoading } = useCopilot();
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, isLoading]);

  const lastMessage = messages[messages.length - 1];
  const suggestions = lastMessage?.role === "assistant" ? lastMessage.suggestedFollowUps : undefined;

  return (
    <Sheet open={isOpen} onOpenChange={(open) => !open && close()}>
      <SheetContent side="right" className="flex w-full flex-col gap-0 p-0 sm:max-w-md">
        <SheetHeader className="border-b border-border">
          <SheetTitle className="flex items-center gap-2">
            <Bot className="size-5 text-primary" />
            Reach Copilot
          </SheetTitle>
        </SheetHeader>

        <div ref={scrollRef} className="flex-1 space-y-4 overflow-y-auto p-4">
          {messages.map((message) => (
            <CopilotMessage key={message.id} message={message} />
          ))}
          {isLoading ? (
            <div className="flex items-center gap-2 text-sm text-muted-foreground">
              <Loader2 className="size-4 animate-spin" /> Thinking…
            </div>
          ) : null}
        </div>

        <CopilotInput onSend={sendMessage} disabled={isLoading} suggestions={isLoading ? undefined : suggestions} />
      </SheetContent>
    </Sheet>
  );
}
