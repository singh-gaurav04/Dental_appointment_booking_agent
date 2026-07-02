from typing import Any, Dict

from fastapi import APIRouter
from pydantic import BaseModel, Field

from src.schemas.vapi_webhook import VapiWebhook
from src.services.webhook_service import WebhookService

vapi_router = APIRouter(
    prefix="/api/v1/vapi",
    tags=["vapi"],
)


class SimulateWebhookRequest(BaseModel):
    message: Dict[str, Any] = Field(..., description="Raw VAPI webhook message payload")


def get_webhook_service() -> WebhookService:
    return WebhookService()


#===========vapi server url webhook===========
@vapi_router.post("/webhook")
async def receive_webhook(payload: VapiWebhook):
    """
    VAPI Server URL webhook for production voice calls.

    Accepts POST requests from VAPI with a `message` payload. Responds to
    `assistant-request`, `tool-calls`, `transcript`, `status-update`,
    `end-of-call-report`, and `conversation-update` events.

    Set this URL in the VAPI dashboard: `{BASE_URL}/api/v1/vapi/webhook`
    """
    webhook_service = get_webhook_service()
    response = await webhook_service.process(payload.model_dump())
    return response


#===========simulate vapi webhook===========
@vapi_router.post("/simulate/webhook")
async def simulate_webhook(payload: SimulateWebhookRequest):
    """
    Simulate a raw VAPI webhook payload for local testing.

    Pass the same `message` object VAPI would send (e.g. `assistant-request`,
    `tool-calls`, `transcript`). Does not require a live VAPI phone call.
    """
    webhook_service = get_webhook_service()
    response = await webhook_service.process({"message": payload.message})
    return response
