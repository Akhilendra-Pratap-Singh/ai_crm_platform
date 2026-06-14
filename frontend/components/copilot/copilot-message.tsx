import { Bot, User } from "lucide-react";

import { cn } from "@/lib/utils";
import { CopilotActionCard } from "@/components/copilot/copilot-action-card";
import type { CopilotMessage as CopilotMessageType } from "@/types/copilot";

export function CopilotMessage({ message }: { message: CopilotMessageType }) {
  const isUser = message.role === "user";

  return (
    <div className={cn("flex gap-2", isUser ? "flex-row-reverse" : "flex-row")}>
      <div
        className={cn(
          "flex size-7 shrink-0 items-center justify-center rounded-full",
          isUser ? "bg-secondary text-secondary-foreground" : "bg-primary text-primary-foreground",
        )}
      >
        {isUser ? <User className="size-3.5" /> : <Bot className="size-3.5" />}
      </div>
      <div className={cn("max-w-[85%] space-y-1", isUser && "items-end")}>
        <div
          className={cn(
            "whitespace-pre-wrap rounded-2xl px-3 py-2 text-sm leading-relaxed",
            isUser ? "bg-primary text-primary-foreground" : "bg-muted text-foreground",
          )}
        >
          {message.content}
        </div>
        {message.actions?.map((action, idx) => <CopilotActionCard key={idx} action={action} />)}
      </div>
    </div>
  );
}
