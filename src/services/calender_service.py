from datetime import datetime, timedelta

from src.core.settings import settings
from src.integrations.google_calendar import GoogleCalendarClient


class CalendarService:

    def __init__(self):
        self.client = GoogleCalendarClient()

    def create_booking(
        self,
        patient_name: str,
        service: str,
        start_time: datetime,
    ):
        end_time = start_time + timedelta(minutes=30)

        event = {
            "summary": f"{service} - {patient_name}",
            "description": f"Dental Appointment for {patient_name}",
            "start": {
                "dateTime": start_time.isoformat(),
                "timeZone": settings.TIMEZONE,
            },
            "end": {
                "dateTime": end_time.isoformat(),
                "timeZone": settings.TIMEZONE,
            },
        }

        return self.client.create_event(event)