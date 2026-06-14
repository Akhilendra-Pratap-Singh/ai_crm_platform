import { useCallback, useState } from "react";
import { useMutation } from "@tanstack/react-query";

import { api } from "@/lib/api";
import type { CopilotChatResponse, CopilotMessage, CopilotMessageHistory } from "@/types/copilot";

const WELCOME_MESSAGE: CopilotMessage = {
  id: "welcome",
  role: "assistant",
  content:
    "Hi! I'm your Reach Copilot. Ask me about your customers, build a segment, draft a campaign, or check performance — and I'll line up the actions for you.",
  suggestedFollowUps: [
    "Show me customers who haven't ordered in 60 days",
    "Draft a WhatsApp win-back message",
    "Summarize my last campaign's performance",
  ],
};

export function useCopilot() {
  const [messages, setMessages] = useState<CopilotMessage[]>([WELCOME_MESSAGE]);

  const mutation = useMutation({
    mutationFn: (payload: { message: string; history: CopilotMessageHistory[] }) =>
      api.post<CopilotChatResponse>("/api/copilot/chat", {
        message: payload.message,
        conversationHistory: payload.history,
      }),
  });

  const sendMessage = useCallback(
    async (content: string) => {
      const trimmed = content.trim();
      if (!trimmed) return;

      const history: CopilotMessageHistory[] = messages
        .filter((m) => m.id !== "welcome")
        .map((m) => ({ role: m.role, content: m.content }));

      const userMessage: CopilotMessage = {
        id: `user-${Date.now()}`,
        role: "user",
        content: trimmed,
      };
      setMessages((prev) => [...prev, userMessage]);

      try {
        const response = await mutation.mutateAsync({ message: trimmed, history });
        const assistantMessage: CopilotMessage = {
          id: `assistant-${Date.now()}`,
          role: "assistant",
          content: response.reply,
          actions: response.actions,
          suggestedFollowUps: response.suggestedFollowUps,
        };
        setMessages((prev) => [...prev, assistantMessage]);
      } catch {
        setMessages((prev) => [
          ...prev,
          {
            id: `assistant-error-${Date.now()}`,
            role: "assistant",
            content: "Sorry, I ran into an error reaching the copilot service. Please try again.",
          },
        ]);
      }
    },
    [messages, mutation],
  );

  return {
    messages,
    sendMessage,
    isLoading: mutation.isPending,
  };
}
