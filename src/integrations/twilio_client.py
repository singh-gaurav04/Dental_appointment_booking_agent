from twilio.rest import Client

from src.core.settings import settings


class TwilioClient:

    def __init__(self):
        self.client = Client(
            settings.TWILIO_ACCOUNT_SID,
            settings.TWILIO_AUTH_TOKEN,
        )

    def send_sms(self, to: str, body: str):
        return self.client.messages.create(
            body=body,
            from_=settings.TWILIO_PHONE_NUMBER,
            to=to,
        )