"""Smoke tests for the Channel Service (Phase 5).

Run from the `backend/` directory with:
    python -m unittest tests.test_channel_service -v
"""

import unittest
import uuid
from datetime import datetime, timezone
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from channel_service.main import app
from channel_service.models.delivery import DeliveryJob
from channel_service.models.probability import CHANNELS, FAILURE_REASONS
from channel_service.schemas.receipt import ReceiptCallback, ReceiptMetadata
from channel_service.services import callback_client, simulator


def _make_send_payload(**overrides) -> dict:
    payload = {
        "campaignId": str(uuid.uuid4()),
        "communicationLogId": str(uuid.uuid4()),
        "customerId": str(uuid.uuid4()),
        "channel": "whatsapp",
        "recipient": "+15551234567",
        "message": "Hello from Reach!",
    }
    payload.update(overrides)
    return payload


def _make_job(channel: str = "whatsapp") -> DeliveryJob:
    return DeliveryJob(
        campaign_id=uuid.uuid4(),
        communication_log_id=uuid.uuid4(),
        customer_id=uuid.uuid4(),
        channel=channel,
        recipient="+15551234567",
        message="Hello from Reach!",
    )


class FakeAsyncClient:
    """Minimal async-context-manager stand-in for httpx.AsyncClient."""

    def __init__(self, results):
        self._results = iter(results)
        self.post = AsyncMock(side_effect=self._post)
        self.calls = 0

    async def _post(self, *args, **kwargs):
        self.calls += 1
        item = next(self._results)
        if isinstance(item, Exception):
            raise item
        return _FakeResponse(is_success=item)

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc_info):
        return False


class _FakeResponse:
    def __init__(self, is_success: bool):
        self.is_success = is_success


class TestHealthEndpoint(unittest.TestCase):
    def test_health_check_returns_ok(self):
        client = TestClient(app)
        response = client.get("/health")

        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["status"], "ok")
        self.assertEqual(body["service"], "channel-service")


class TestSendEndpointValidation(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    @patch("channel_service.routers.send.schedule_delivery")
    def test_send_returns_202_and_schedules_delivery(self, mock_schedule):
        payload = _make_send_payload()
        response = self.client.post("/send", json=payload)

        self.assertEqual(response.status_code, 202)
        body = response.json()
        self.assertEqual(body["communicationLogId"], payload["communicationLogId"])
        self.assertEqual(body["status"], "queued")
        mock_schedule.assert_called_once()

    @patch("channel_service.routers.send.schedule_delivery")
    def test_send_accepts_every_supported_channel(self, mock_schedule):
        for channel in CHANNELS:
            payload = _make_send_payload(channel=channel)
            response = self.client.post("/send", json=payload)
            self.assertEqual(response.status_code, 202, channel)

    @patch("channel_service.routers.send.schedule_delivery")
    def test_send_rejects_unsupported_channel(self, mock_schedule):
        payload = _make_send_payload(channel="carrier-pigeon")
        response = self.client.post("/send", json=payload)

        self.assertEqual(response.status_code, 422)
        mock_schedule.assert_not_called()

    @patch("channel_service.routers.send.schedule_delivery")
    def test_send_rejects_blank_message(self, mock_schedule):
        payload = _make_send_payload(message="   ")
        response = self.client.post("/send", json=payload)

        self.assertEqual(response.status_code, 422)
        mock_schedule.assert_not_called()

    @patch("channel_service.routers.send.schedule_delivery")
    def test_send_rejects_missing_field(self, mock_schedule):
        payload = _make_send_payload()
        del payload["recipient"]
        response = self.client.post("/send", json=payload)

        self.assertEqual(response.status_code, 422)
        mock_schedule.assert_not_called()


class TestSimulationCascade(unittest.IsolatedAsyncioTestCase):
    @patch("channel_service.services.simulator.asyncio.sleep", new_callable=AsyncMock)
    @patch("channel_service.services.simulator.send_receipt", new_callable=AsyncMock)
    @patch("channel_service.services.simulator.random.uniform", return_value=0.0)
    @patch("channel_service.services.simulator.random.random", return_value=0.0)
    async def test_every_stage_succeeds(self, mock_random, mock_uniform, mock_send_receipt, mock_sleep):
        job = _make_job("whatsapp")
        await simulator._simulate_cascade(job)

        statuses = [call.args[0].status for call in mock_send_receipt.call_args_list]
        self.assertEqual(statuses, ["delivered", "opened", "read", "clicked"])
        for call in mock_send_receipt.call_args_list:
            receipt: ReceiptCallback = call.args[0]
            self.assertEqual(receipt.communication_log_id, job.communication_log_id)
            self.assertEqual(receipt.campaign_id, job.campaign_id)
            self.assertIsNone(receipt.metadata.failure_reason)

    @patch("channel_service.services.simulator.asyncio.sleep", new_callable=AsyncMock)
    @patch("channel_service.services.simulator.send_receipt", new_callable=AsyncMock)
    @patch("channel_service.services.simulator.random.uniform", return_value=0.0)
    @patch("channel_service.services.simulator.random.random", return_value=1.0)
    async def test_initial_delivery_failure_reports_failed_with_reason(
        self, mock_random, mock_uniform, mock_send_receipt, mock_sleep
    ):
        job = _make_job("sms")
        await simulator._simulate_cascade(job)

        mock_send_receipt.assert_awaited_once()
        receipt: ReceiptCallback = mock_send_receipt.call_args_list[0].args[0]
        self.assertEqual(receipt.status, "failed")
        self.assertIn(receipt.metadata.failure_reason, FAILURE_REASONS["sms"])

    @patch("channel_service.services.simulator.asyncio.sleep", new_callable=AsyncMock)
    @patch("channel_service.services.simulator.send_receipt", new_callable=AsyncMock)
    @patch("channel_service.services.simulator.random.uniform", return_value=0.0)
    @patch("channel_service.services.simulator.random.random", side_effect=[0.0, 1.0, 1.0, 1.0])
    async def test_stalling_after_delivery_does_not_report_failed(
        self, mock_random, mock_uniform, mock_send_receipt, mock_sleep
    ):
        job = _make_job("email")
        await simulator._simulate_cascade(job)

        statuses = [call.args[0].status for call in mock_send_receipt.call_args_list]
        self.assertEqual(statuses, ["delivered"])


class TestCallbackClient(unittest.IsolatedAsyncioTestCase):
    def _make_receipt(self) -> ReceiptCallback:
        return ReceiptCallback(
            communication_log_id=uuid.uuid4(),
            campaign_id=uuid.uuid4(),
            status="delivered",
            timestamp=datetime.now(timezone.utc),
            metadata=ReceiptMetadata(),
        )

    @patch("channel_service.services.callback_client.asyncio.sleep", new_callable=AsyncMock)
    async def test_succeeds_on_first_attempt_without_sleeping(self, mock_sleep):
        fake_client = FakeAsyncClient([True])
        with patch(
            "channel_service.services.callback_client.httpx.AsyncClient",
            return_value=fake_client,
        ):
            result = await callback_client.send_receipt(self._make_receipt())

        self.assertTrue(result)
        self.assertEqual(fake_client.calls, 1)
        mock_sleep.assert_not_called()

    @patch("channel_service.services.callback_client.asyncio.sleep", new_callable=AsyncMock)
    async def test_retries_after_failure_then_succeeds(self, mock_sleep):
        fake_client = FakeAsyncClient([False, True])
        with patch(
            "channel_service.services.callback_client.httpx.AsyncClient",
            return_value=fake_client,
        ):
            result = await callback_client.send_receipt(self._make_receipt())

        self.assertTrue(result)
        self.assertEqual(fake_client.calls, 2)
        mock_sleep.assert_awaited_once()

    @patch("channel_service.services.callback_client._dead_letter")
    @patch("channel_service.services.callback_client.asyncio.sleep", new_callable=AsyncMock)
    async def test_exhausts_retries_and_dead_letters(self, mock_sleep, mock_dead_letter):
        receipt = self._make_receipt()
        fake_client = FakeAsyncClient([False, False, False, False])
        with patch(
            "channel_service.services.callback_client.httpx.AsyncClient",
            return_value=fake_client,
        ):
            result = await callback_client.send_receipt(receipt)

        self.assertFalse(result)
        self.assertEqual(fake_client.calls, len(callback_client.RETRY_DELAYS_SECONDS))
        mock_dead_letter.assert_called_once_with(receipt)


if __name__ == "__main__":
    unittest.main()
