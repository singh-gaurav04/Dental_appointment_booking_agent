from google.oauth2 import service_account
from googleapiclient.discovery import build

from src.core.settings import settings

SCOPES = ["https://www.googleapis.com/auth/calendar"]


class GoogleCalendarClient:

    def __init__(self):
        credentials = service_account.Credentials.from_service_account_file(
            settings.GOOGLE_SERVICE_ACCOUNT_FILE,
            scopes=SCOPES,
        )

        self.service = build(
            "calendar",
            "v3",
            credentials=credentials,
            cache_discovery=False,
        )

    def create_event(self, event):
        return (
            self.service.events()
            .insert(
                calendarId=settings.GOOGLE_CALENDAR_ID,
                body=event,
            )
            .execute()
        )

    def delete_event(self, event_id):
        self.service.events().delete(
            calendarId=settings.GOOGLE_CALENDAR_ID,
            eventId=event_id,
        ).execute()