"""TDD §5.7 / §6.3: the Reach Copilot conversational service - a controlled,
multi-turn Groq tool-calling loop layered over the existing service layer."""

import json
import logging
from typing import Any

from app.ai.analytics_agent import AnalyticsAgent
from app.ai.groq_client import GroqClient, GroqToolCall
from app.ai.prompts import COPILOT_SYSTEM_PROMPT
from app.ai.segmentation_agent import SegmentationAgent
from app.ai.tools import ALL_TOOLS, ToolContext, ToolExecutionError, ToolResult, execute_tool
from app.schemas.copilot import CopilotAction, CopilotChatRequest, CopilotChatResponse
from app.services.analytics_service import AnalyticsService
from app.services.campaign_service import CampaignService
from app.services.customer_service import CustomerService
from app.services.exceptions import ServiceError
from app.services.segment_service import SegmentService

logger = logging.getLogger(__name__)

MAX_TOOL_ITERATIONS = 3
COPILOT_TEMPERATURE = 0.4
COPILOT_MAX_TOKENS = 1000

DEFAULT_FOLLOW_UPS: list[str] = [
    "Show me today's dashboard stats",
    "Find customers who haven't ordered in 60 days",
    "Suggest a channel for my next campaign",
]

_FOLLOW_UPS_BY_ACTION: dict[str, str] = {
    "segment_preview": "Save this as a segment",
    "segment_created": "Draft a campaign for this segment",
    "campaign_created": "Show me analytics for this campaign",
    "analytics_summary": "Which segment should I target next?",
}


class CopilotService:
    """Orchestrates the copilot chat loop: system prompt + history + user
    message -> Groq -> (tool calls -> service calls -> Groq)* -> reply."""

    def __init__(
        self,
        groq_client: GroqClient,
        segment_service: SegmentService,
        campaign_service: CampaignService,
        analytics_service: AnalyticsService,
        customer_service: CustomerService,
    ) -> None:
        self.groq_client = groq_client
        self.segmentation_agent = SegmentationAgent(groq_client)
        self.analytics_agent = AnalyticsAgent(groq_client)
        self.tool_context = ToolContext(
            segment_service=segment_service,
            campaign_service=campaign_service,
            analytics_service=analytics_service,
            customer_service=customer_service,
            segmentation_agent=self.segmentation_agent,
            analytics_agent=self.analytics_agent,
        )

    async def chat(self, request: CopilotChatRequest) -> CopilotChatResponse:
        messages: list[dict[str, Any]] = [{"role": "system", "content": COPILOT_SYSTEM_PROMPT}]
        messages.extend({"role": turn.role, "content": turn.content} for turn in request.conversation_history)
        messages.append({"role": "user", "content": request.message})

        actions: list[CopilotAction] = []

        for _ in range(MAX_TOOL_ITERATIONS):
            response = await self.groq_client.chat(
                messages, tools=ALL_TOOLS, temperature=COPILOT_TEMPERATURE, max_tokens=COPILOT_MAX_TOKENS
            )

            if not response.tool_calls:
                return _build_response(response.content or "", actions)

            messages.append(_assistant_message(response.content, response.tool_calls))

            for tool_call in response.tool_calls:
                tool_content, action = await self._run_tool(tool_call)
                if action is not None:
                    actions.append(action)
                messages.append(
                    {"role": "tool", "tool_call_id": tool_call.id, "content": json.dumps(tool_content, default=str)}
                )

        final_response = await self.groq_client.chat(messages, temperature=COPILOT_TEMPERATURE, max_tokens=COPILOT_MAX_TOKENS)
        return _build_response(final_response.content or "", actions)

    async def _run_tool(self, tool_call: GroqToolCall) -> tuple[dict[str, Any], CopilotAction | None]:
        try:
            arguments = json.loads(tool_call.arguments or "{}")
        except json.JSONDecodeError as exc:
            logger.warning("Tool '%s' returned invalid arguments JSON: %s", tool_call.name, exc)
            return {"error": f"Invalid arguments JSON: {exc}"}, None

        try:
            result: ToolResult = await execute_tool(tool_call.name, arguments, self.tool_context)
        except (ToolExecutionError, ServiceError, ValueError) as exc:
            logger.info("Tool '%s' failed: %s", tool_call.name, exc)
            return {"error": str(exc)}, None

        return result.content, result.action


def _assistant_message(content: str | None, tool_calls: list[GroqToolCall]) -> dict[str, Any]:
    return {
        "role": "assistant",
        "content": content,
        "tool_calls": [
            {"id": tc.id, "type": "function", "function": {"name": tc.name, "arguments": tc.arguments}}
            for tc in tool_calls
        ],
    }


def _build_response(reply: str, actions: list[CopilotAction]) -> CopilotChatResponse:
    return CopilotChatResponse(reply=reply, actions=actions, suggested_follow_ups=_suggest_follow_ups(actions))


def _suggest_follow_ups(actions: list[CopilotAction]) -> list[str]:
    if not actions:
        return list(DEFAULT_FOLLOW_UPS)

    suggestions: list[str] = []
    for action in actions:
        follow_up = _FOLLOW_UPS_BY_ACTION.get(action.type)
        if follow_up and follow_up not in suggestions:
            suggestions.append(follow_up)

    return suggestions or list(DEFAULT_FOLLOW_UPS)
