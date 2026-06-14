import logging
import uuid
from collections.abc import Sequence
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.campaign import Campaign
from app.models.communication_log import CommunicationLog
from app.repositories.campaign_repository import CampaignRepository
from app.repositories.communication_log_repository import CommunicationLogRepository
from app.schemas.campaign import (
    CampaignCreate,
    CampaignDetailInfo,
    CampaignDetailResponse,
    CampaignListItem,
    CampaignPredictResponse,
    DeliveryFunnelStage,
    RecipientLog,
)
from app.schemas.receipt import ReceiptCallback, ReceiptResponse
from app.services import channel_client
from app.services.customer_service import CustomerService
from app.services.exceptions import ConflictError, NotFoundError, ValidationError
from app.services.segment_service import SegmentService
from app.utils.constants import (
    CAMPAIGN_PREDICTION_BASE_RATES,
    CAMPAIGN_STATUSES,
    COMMUNICATION_STATUS_ORDER,
    HEALTH_SCORE_PREDICTION_MODIFIERS,
    PREDICTION_CAPS,
)

logger = logging.getLogger(__name__)

# Statuses from which a receipt can report "failed" (delivery never succeeded)
_FAILABLE_STATUSES: tuple[str, ...] = ("pending", "sent")


class CampaignService:
    def __init__(
        self,
        db: AsyncSession,
        campaign_repo: CampaignRepository,
        communication_log_repo: CommunicationLogRepository,
        segment_service: SegmentService,
        customer_service: CustomerService,
    ) -> None:
        self.db = db
        self.campaign_repo = campaign_repo
        self.communication_log_repo = communication_log_repo
        self.segment_service = segment_service
        self.customer_service = customer_service

    async def get_campaign(self, campaign_id: uuid.UUID) -> Campaign:
        campaign = await self.campaign_repo.get_by_id(campaign_id)
        if campaign is None:
            raise NotFoundError(f"Campaign {campaign_id} not found")
        return campaign

    async def list_campaigns(
        self, *, page: int = 1, limit: int = 20, status: str | None = None
    ) -> tuple[Sequence[CampaignListItem], int]:
        if status is not None and status not in CAMPAIGN_STATUSES:
            raise ValidationError(f"Invalid status '{status}'. Allowed: {', '.join(CAMPAIGN_STATUSES)}")

        campaigns, total = await self.campaign_repo.list_campaigns(page=page, limit=limit, status=status)
        items = [
            CampaignListItem(
                id=campaign.id,
                name=campaign.name,
                segment_name=campaign.segment.name,
                channel=campaign.channel,
                status=campaign.status,
                total_sent=campaign.total_sent,
                total_delivered=campaign.total_delivered,
                total_failed=campaign.total_failed,
                total_opened=campaign.total_opened,
                sent_at=campaign.sent_at,
                created_at=campaign.created_at,
            )
            for campaign in campaigns
        ]
        return items, total

    async def get_campaign_detail(self, campaign_id: uuid.UUID) -> CampaignDetailResponse:
        campaign = await self.get_campaign(campaign_id)
        recipient_rows = await self.communication_log_repo.list_by_campaign_with_customer(campaign_id)

        detail = CampaignDetailInfo(
            id=campaign.id,
            name=campaign.name,
            segment_id=campaign.segment_id,
            segment_name=campaign.segment.name,
            channel=campaign.channel,
            message_body=campaign.message_body,
            subject=campaign.subject,
            status=campaign.status,
            total_sent=campaign.total_sent,
            total_delivered=campaign.total_delivered,
            total_failed=campaign.total_failed,
            total_opened=campaign.total_opened,
            total_read=campaign.total_read,
            total_clicked=campaign.total_clicked,
            ai_summary=campaign.ai_summary,
            predicted_delivery_rate=campaign.predicted_delivery_rate,
            predicted_open_rate=campaign.predicted_open_rate,
            predicted_click_rate=campaign.predicted_click_rate,
            sent_at=campaign.sent_at,
            completed_at=campaign.completed_at,
        )
        recipients = [
            RecipientLog(
                customer_id=log.customer_id,
                customer_name=name,
                customer_email=email,
                status=log.status,
                sent_at=log.sent_at,
                delivered_at=log.delivered_at,
                opened_at=log.opened_at,
                read_at=log.read_at,
                clicked_at=log.clicked_at,
                failure_reason=log.failure_reason,
            )
            for log, name, email in recipient_rows
        ]

        return CampaignDetailResponse(
            campaign=detail,
            delivery_funnel=self._build_delivery_funnel(campaign),
            recipients=recipients,
        )

    async def predict(self, segment_id: uuid.UUID, channel: str) -> CampaignPredictResponse:
        """TDD §14.3: base channel rates adjusted by the segment's average health score."""
        avg_health_score = await self.segment_service.get_average_health_score_for_segment(segment_id)
        modifier = self._resolve_health_modifier(avg_health_score)
        base_rates = CAMPAIGN_PREDICTION_BASE_RATES[channel]

        return CampaignPredictResponse(
            predicted_delivery_rate=min(base_rates["delivery"] * modifier, PREDICTION_CAPS["delivery"]),
            predicted_open_rate=min(base_rates["open"] * modifier, PREDICTION_CAPS["open"]),
            predicted_click_rate=min(base_rates["click"] * modifier, PREDICTION_CAPS["click"]),
        )

    async def create_campaign(self, data: CampaignCreate) -> Campaign:
        """TDD §5.4 / §1.2: validate the segment, store predictions, and - if
        `sendImmediately` - materialize the send list as pending communication
        logs and move the campaign to 'sending'."""
        await self.segment_service.get_segment(data.segment_id)
        predicted = await self.predict(data.segment_id, data.channel)

        campaign = await self.campaign_repo.create(
            {
                "name": data.name,
                "segment_id": data.segment_id,
                "channel": data.channel,
                "message_body": data.message_body,
                "subject": data.subject,
                "status": "draft",
                "predicted_delivery_rate": _to_rate_decimal(predicted.predicted_delivery_rate),
                "predicted_open_rate": _to_rate_decimal(predicted.predicted_open_rate),
                "predicted_click_rate": _to_rate_decimal(predicted.predicted_click_rate),
            }
        )

        if data.send_immediately:
            await self._dispatch(campaign)

        await self.db.commit()
        await self.db.refresh(campaign)
        logger.info("Created campaign id=%s name=%s status=%s", campaign.id, campaign.name, campaign.status)
        return campaign

    async def process_receipt(self, receipt: ReceiptCallback) -> ReceiptResponse:
        """TDD §5.5 / §11.2: idempotent, forward-only delivery status update.
        Increments the campaign's funnel counters, refreshes the recipient's
        health score on engagement events, and completes the campaign once
        every recipient has reached a terminal state."""
        log = await self.communication_log_repo.get_by_id(receipt.communication_log_id)
        if log is None:
            raise NotFoundError(f"Communication log {receipt.communication_log_id} not found")
        if log.campaign_id != receipt.campaign_id:
            raise ValidationError("campaignId does not match the communication log's campaign")

        previous_status = log.status

        if previous_status == receipt.status:
            return ReceiptResponse(
                acknowledged=True, log_id=log.id, previous_status=previous_status, new_status=log.status
            )

        if not self._is_forward_transition(previous_status, receipt.status):
            raise ConflictError(
                f"Cannot transition communication log {log.id} from '{previous_status}' to '{receipt.status}'"
            )

        timestamp_field = f"{receipt.status}_at"
        update_data: dict = {"status": receipt.status, timestamp_field: receipt.timestamp}
        if receipt.status == "failed":
            update_data["failure_reason"] = receipt.metadata.failure_reason
        await self.communication_log_repo.update(log, update_data)

        campaign = await self.campaign_repo.increment_counters(log.campaign_id, **{f"total_{receipt.status}": 1})

        if receipt.status in ("opened", "read", "clicked"):
            customer = await self.customer_service.get_customer(log.customer_id)
            await self.customer_service.recompute_health_and_churn(customer)

        await self._maybe_complete_campaign(campaign)

        await self.db.commit()
        logger.info("Processed receipt log_id=%s %s -> %s", log.id, previous_status, receipt.status)
        return ReceiptResponse(
            acknowledged=True, log_id=log.id, previous_status=previous_status, new_status=receipt.status
        )

    async def _dispatch(self, campaign: Campaign) -> None:
        """Materialize the send list as pending communication_logs, mark the
        campaign 'sending' (or 'completed' immediately for an empty
        audience), and fan the messages out to the Channel Service."""
        customer_ids = await self.segment_service.get_customer_ids_for_segment(campaign.segment_id)

        logs: Sequence[CommunicationLog] = []
        if customer_ids:
            logs = [
                CommunicationLog(
                    campaign_id=campaign.id, customer_id=customer_id, channel=campaign.channel, status="pending"
                )
                for customer_id in customer_ids
            ]
            await self.communication_log_repo.bulk_create(logs)

        now = datetime.now(timezone.utc)
        campaign.total_sent = len(customer_ids)
        campaign.sent_at = now
        if customer_ids:
            campaign.status = "sending"
        else:
            campaign.status = "completed"
            campaign.completed_at = now
        await self.db.flush()

        if logs:
            await self._send_to_channel_service(campaign, logs)

    async def _send_to_channel_service(self, campaign: Campaign, logs: Sequence[CommunicationLog]) -> None:
        """TDD §8.2/§8.5: POST each recipient's message to the Channel
        Service's `/send` endpoint. On acceptance, mark the communication log
        'sent'; the Channel Service reports further progress asynchronously
        via `POST /api/receipts`."""
        now = datetime.now(timezone.utc)
        for log in logs:
            customer = await self.customer_service.get_customer(log.customer_id)
            recipient = customer.email if campaign.channel == "email" else customer.phone
            if not recipient:
                logger.warning(
                    "Skipping dispatch of communication_log_id=%s: customer %s has no %s",
                    log.id,
                    customer.id,
                    "email" if campaign.channel == "email" else "phone",
                )
                continue

            message = campaign.message_body.replace("{{name}}", customer.name)
            accepted = await channel_client.send_message(
                campaign_id=campaign.id,
                communication_log_id=log.id,
                customer_id=customer.id,
                channel=campaign.channel,
                recipient=recipient,
                message=message,
            )
            if accepted:
                await self.communication_log_repo.update(
                    log, {"status": "sent", "sent_at": now, "personalized_message": message}
                )

    async def _maybe_complete_campaign(self, campaign: Campaign) -> None:
        if campaign.status != "sending":
            return
        if campaign.total_delivered + campaign.total_failed >= campaign.total_sent:
            campaign.status = "completed"
            campaign.completed_at = datetime.now(timezone.utc)
            await self.db.flush()
            logger.info(
                "Campaign id=%s completed (delivered=%d failed=%d sent=%d)",
                campaign.id,
                campaign.total_delivered,
                campaign.total_failed,
                campaign.total_sent,
            )

    @staticmethod
    def _is_forward_transition(previous_status: str, new_status: str) -> bool:
        if previous_status == "failed":
            return False
        if new_status == "failed":
            return previous_status in _FAILABLE_STATUSES
        try:
            previous_index = COMMUNICATION_STATUS_ORDER.index(previous_status)
            new_index = COMMUNICATION_STATUS_ORDER.index(new_status)
        except ValueError:
            return False
        return new_index > previous_index

    @staticmethod
    def _resolve_health_modifier(avg_health_score: float) -> float:
        for threshold, modifier in HEALTH_SCORE_PREDICTION_MODIFIERS:
            if avg_health_score >= threshold:
                return modifier
        return HEALTH_SCORE_PREDICTION_MODIFIERS[-1][1]

    @staticmethod
    def _build_delivery_funnel(campaign: Campaign) -> list[DeliveryFunnelStage]:
        total_sent = campaign.total_sent
        stages = (
            ("sent", campaign.total_sent),
            ("delivered", campaign.total_delivered),
            ("opened", campaign.total_opened),
            ("read", campaign.total_read),
            ("clicked", campaign.total_clicked),
            ("failed", campaign.total_failed),
        )
        return [
            DeliveryFunnelStage(
                stage=stage,
                count=count,
                percentage=round((count / total_sent * 100), 2) if total_sent else 0.0,
            )
            for stage, count in stages
        ]


def _to_rate_decimal(value: float) -> Decimal:
    return Decimal(str(round(value, 2)))
