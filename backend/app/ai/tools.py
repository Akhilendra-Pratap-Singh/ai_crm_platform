"""Tool/function definitions for the Groq tool-calling loop (TDD §6.2) and
their execution against the existing service layer.

Each tool's `parameters` is an OpenAI/Groq-compatible JSON schema. `execute_tool`
validates arguments with the existing Pydantic schemas, calls the relevant
service, and returns a `ToolResult` containing the (JSON-serializable) content
to feed back to the model plus an optional `CopilotAction` for the frontend.
"""

import logging
import uuid
from dataclasses import dataclass
from typing import Any

from app.ai.analytics_agent import AnalyticsAgent
from app.ai.segmentation_agent import SegmentationAgent
from app.schemas.campaign import CampaignCreate
from app.schemas.copilot import CopilotAction
from app.schemas.segment import SegmentCreate, SegmentRules
from app.services.analytics_service import AnalyticsService
from app.services.campaign_service import CampaignService
from app.services.customer_service import CustomerService
from app.services.segment_service import SegmentService
from app.utils.constants import CHANNELS, OPERATORS, SEGMENT_FIELDS, SEGMENT_LOGIC

logger = logging.getLogger(__name__)


class ToolExecutionError(Exception):
    """Raised when a tool call has invalid/unresolvable arguments. Caught by
    `CopilotService` and surfaced to the model as a tool error result."""


# ---------------------------------------------------------------------------
# Tool definitions (Groq/OpenAI "tools" format)
# ---------------------------------------------------------------------------

_SEGMENT_RULES_SCHEMA: dict[str, Any] = {
    "type": "object",
    "description": "Structured audience filter rules.",
    "properties": {
        "logic": {"type": "string", "enum": list(SEGMENT_LOGIC)},
        "conditions": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "properties": {
                    "field": {"type": "string", "enum": list(SEGMENT_FIELDS)},
                    "operator": {"type": "string", "enum": list(OPERATORS)},
                    "value": {
                        "description": (
                            "Comparison value: a string for name/email/city/churn_risk, "
                            "or a number (days, for within_days/not_within_days) otherwise."
                        )
                    },
                },
                "required": ["field", "operator", "value"],
            },
        },
    },
    "required": ["logic", "conditions"],
}

CREATE_SEGMENT_TOOL: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "create_segment",
        "description": (
            "Save a new customer segment. Provide structured 'rules', or an "
            "'audience_description' in natural language which will be "
            "translated into rules automatically."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Name for the new segment."},
                "description": {"type": "string", "description": "Optional human-readable description of the segment."},
                "rules": _SEGMENT_RULES_SCHEMA,
                "audience_description": {
                    "type": "string",
                    "description": "Natural-language audience description, used to generate 'rules' if 'rules' is omitted.",
                },
            },
            "required": ["name"],
        },
    },
}

PREVIEW_SEGMENT_TOOL: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "preview_segment",
        "description": (
            "Preview the audience size and a sample of matching customers for "
            "a set of segment rules, without saving anything. Provide "
            "structured 'rules', or an 'audience_description' in natural "
            "language which will be translated into rules automatically."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "rules": _SEGMENT_RULES_SCHEMA,
                "audience_description": {
                    "type": "string",
                    "description": "Natural-language audience description, used to generate 'rules' if 'rules' is omitted.",
                },
            },
        },
    },
}

CREATE_CAMPAIGN_TOOL: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "create_campaign",
        "description": (
            "Create a campaign for a segment on a channel, with predicted "
            "delivery/open/click rates computed automatically. Optionally "
            "send it immediately."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Campaign name."},
                "segment_id": {"type": "string", "format": "uuid", "description": "Target segment ID."},
                "channel": {"type": "string", "enum": list(CHANNELS)},
                "message_body": {"type": "string", "description": "The message to send."},
                "subject": {"type": "string", "description": "Required when channel is 'email'."},
                "send_immediately": {
                    "type": "boolean",
                    "description": "Whether to send the campaign immediately. Defaults to false.",
                },
            },
            "required": ["name", "segment_id", "channel", "message_body"],
        },
    },
}

PREDICT_CAMPAIGN_TOOL: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "predict_campaign",
        "description": "Predict delivery, open, and click rates for a segment + channel, before creating a campaign.",
        "parameters": {
            "type": "object",
            "properties": {
                "segment_id": {"type": "string", "format": "uuid"},
                "channel": {"type": "string", "enum": list(CHANNELS)},
            },
            "required": ["segment_id", "channel"],
        },
    },
}

GET_ANALYTICS_TOOL: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "get_analytics",
        "description": (
            "Get dashboard-level analytics: total customers, orders, revenue, "
            "churn distribution, recent campaigns, and an AI-generated business insight."
        ),
        "parameters": {"type": "object", "properties": {}},
    },
}

GET_CUSTOMER_INSIGHTS_TOOL: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "get_customer_insights",
        "description": "Get a summary of the overall customer base: total customers, average spend, churn rate, and top cities.",
        "parameters": {"type": "object", "properties": {}},
    },
}

ALL_TOOLS: list[dict[str, Any]] = [
    CREATE_SEGMENT_TOOL,
    PREVIEW_SEGMENT_TOOL,
    CREATE_CAMPAIGN_TOOL,
    PREDICT_CAMPAIGN_TOOL,
    GET_ANALYTICS_TOOL,
    GET_CUSTOMER_INSIGHTS_TOOL,
]


# ---------------------------------------------------------------------------
# Execution
# ---------------------------------------------------------------------------


@dataclass
class ToolContext:
    segment_service: SegmentService
    campaign_service: CampaignService
    analytics_service: AnalyticsService
    customer_service: CustomerService
    segmentation_agent: SegmentationAgent
    analytics_agent: AnalyticsAgent


@dataclass
class ToolResult:
    content: dict[str, Any]
    action: CopilotAction | None = None


async def execute_tool(name: str, arguments: dict[str, Any], context: ToolContext) -> ToolResult:
    handler = _HANDLERS.get(name)
    if handler is None:
        raise ToolExecutionError(f"Unknown tool '{name}'")
    return await handler(arguments, context)


async def _resolve_rules(arguments: dict[str, Any], context: ToolContext) -> SegmentRules:
    raw_rules = arguments.get("rules")
    if raw_rules:
        try:
            return SegmentRules.model_validate(raw_rules)
        except ValueError as exc:
            raise ToolExecutionError(f"Invalid segment rules: {exc}") from exc

    description = arguments.get("audience_description")
    if not description:
        raise ToolExecutionError("Either 'rules' or 'audience_description' is required")

    try:
        return await context.segmentation_agent.generate_rules(description)
    except ValueError as exc:
        raise ToolExecutionError(str(exc)) from exc


async def _handle_create_segment(arguments: dict[str, Any], context: ToolContext) -> ToolResult:
    name = arguments.get("name")
    if not name:
        raise ToolExecutionError("create_segment requires 'name'")

    rules = await _resolve_rules(arguments, context)
    data = SegmentCreate(name=name, description=arguments.get("description"), rules=rules, created_by="ai")
    segment = await context.segment_service.create_segment(data)

    payload = {"segmentId": str(segment.id), "name": segment.name, "audienceCount": segment.audience_count}
    return ToolResult(content=payload, action=CopilotAction(type="segment_created", data=payload))


async def _handle_preview_segment(arguments: dict[str, Any], context: ToolContext) -> ToolResult:
    rules = await _resolve_rules(arguments, context)
    preview = await context.segment_service.preview_segment(rules)

    payload = {
        "rules": rules.model_dump(by_alias=True),
        "audienceCount": preview.audience_count,
        "sample": [customer.model_dump(by_alias=True) for customer in preview.sample],
    }
    return ToolResult(content=payload, action=CopilotAction(type="segment_preview", data=payload))


async def _handle_create_campaign(arguments: dict[str, Any], context: ToolContext) -> ToolResult:
    try:
        segment_id = uuid.UUID(str(arguments["segment_id"]))
        data = CampaignCreate(
            name=arguments["name"],
            segment_id=segment_id,
            channel=arguments["channel"],
            message_body=arguments["message_body"],
            subject=arguments.get("subject"),
            send_immediately=bool(arguments.get("send_immediately", False)),
        )
    except (KeyError, ValueError) as exc:
        raise ToolExecutionError(f"Invalid create_campaign arguments: {exc}") from exc

    campaign = await context.campaign_service.create_campaign(data)
    payload = {
        "campaignId": str(campaign.id),
        "name": campaign.name,
        "status": campaign.status,
        "totalSent": campaign.total_sent,
    }
    return ToolResult(content=payload, action=CopilotAction(type="campaign_created", data=payload))


async def _handle_predict_campaign(arguments: dict[str, Any], context: ToolContext) -> ToolResult:
    try:
        segment_id = uuid.UUID(str(arguments["segment_id"]))
        channel = arguments["channel"]
    except (KeyError, ValueError) as exc:
        raise ToolExecutionError(f"Invalid predict_campaign arguments: {exc}") from exc

    if channel not in CHANNELS:
        raise ToolExecutionError(f"Invalid channel '{channel}'. Allowed: {', '.join(CHANNELS)}")

    prediction = await context.campaign_service.predict(segment_id, channel)
    return ToolResult(content=prediction.model_dump(by_alias=True))


async def _handle_get_analytics(_arguments: dict[str, Any], context: ToolContext) -> ToolResult:
    stats = await context.analytics_service.get_dashboard_stats()
    summary = await context.analytics_agent.generate_insight(stats)

    payload = {"summary": summary, "stats": stats.model_dump(by_alias=True)}
    return ToolResult(content=payload, action=CopilotAction(type="analytics_summary", data=payload))


async def _handle_get_customer_insights(_arguments: dict[str, Any], context: ToolContext) -> ToolResult:
    insights = await context.customer_service.get_customer_insights()
    return ToolResult(content=insights)


_HANDLERS = {
    "create_segment": _handle_create_segment,
    "preview_segment": _handle_preview_segment,
    "create_campaign": _handle_create_campaign,
    "predict_campaign": _handle_predict_campaign,
    "get_analytics": _handle_get_analytics,
    "get_customer_insights": _handle_get_customer_insights,
}
