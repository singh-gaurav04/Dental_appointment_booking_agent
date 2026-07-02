from fastapi import APIRouter
from src.schemas.vapi_webhook import VapiWebhook
from src.services.webhook_service import WebhookService

webhook_service = WebhookService()

appointment_router = APIRouter(
    prefix="/api/v1/appointments",
    tags=["appointments"],
)

#===========create appointment endpoint===========
@appointment_router.post("/webhooks/vapi")
async def receive_webhook(payload: VapiWebhook):

    response = await webhook_service.process(payload)

    return {
        "response": response
    }