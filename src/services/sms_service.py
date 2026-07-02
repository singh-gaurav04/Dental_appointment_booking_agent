from src.integrations.twilio_client import TwilioClient
from src.schemas.sms import SMSResponse


class SMSService:

    def __init__(self):
        self.client = TwilioClient()

    def send_confirmation(
        self,
        patient_name: str,
        phone_number: str,
        service: str,
        appointment_date: str,
        appointment_time: str,
    ) -> SMSResponse:

        message = (
            f"Hi {patient_name}, your {service} appointment has been "
            f"confirmed for {appointment_date} at {appointment_time}. "
            "Thank you for choosing SmileCare Dental!"
        )

        sms = self.client.send_sms(
            to=phone_number,
            body=message,
        )

        return SMSResponse(
            sid=sms.sid,
            status=sms.status,
        )