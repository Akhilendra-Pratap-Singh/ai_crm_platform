import type { Channel } from "./campaign";

export type CopilotRole = "user" | "assistant";

export interface CopilotMessageHistory {
  role: CopilotRole;
  content: string;
}

export interface CopilotChatRequest {
  message: string;
  conversationHistory: CopilotMessageHistory[];
}

export type CopilotActionType =
  | "segment_preview"
  | "segment_created"
  | "campaign_draft"
  | "campaign_created"
  | "analytics_summary";

export interface CopilotAction {
  type: CopilotActionType;
  data: Record<string, unknown>;
}

export interface CopilotChatResponse {
  reply: string;
  actions: CopilotAction[];
  suggestedFollowUps: string[];
}

export interface CopilotMessage {
  id: string;
  role: CopilotRole;
  content: string;
  actions?: CopilotAction[];
  suggestedFollowUps?: string[];
}

export type DraftMessageVariant = "draft" | "rewrite" | "shorter" | "more_casual";

export interface DraftMessageRequest {
  channel: Channel;
  goal: string;
  segmentContext: string;
  variant?: DraftMessageVariant;
  existingMessage?: string | null;
}

export interface DraftMessageResponse {
  messageBody: string;
  subject?: string | null;
}

export interface RecommendChannelRequest {
  segmentId: string;
  goal?: string | null;
}

export interface RecommendChannelResponse {
  recommendedChannel: Channel;
  reasoning: string;
}
