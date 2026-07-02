from google.oauth2 import service_account
from googleapiclient.discovery import build

from src.core.settings import resolve_project_path, settings

SCOPES = ["https://www.googleapis.com/auth/calendar"]


class GoogleCalendarClient:

    def __init__(self):
        self._service = None

    @property
    def service(self):
        if self._service is None:
            service_account_path = resolve_project_path(
                settings.GOOGLE_SERVICE_ACCOUNT_FILE
            )
            credentials = service_account.Credentials.from_service_account_file(
                str(service_account_path),
                scopes=SCOPES,
            )
            self._service = build(
                "calendar",
                "v3",
                credentials=credentials,
                cache_discovery=False,
            )
        return self._service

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

    def list_events(self, time_min: str, time_max: str):
        return (
            self.service.events()
            .list(
                calendarId=settings.GOOGLE_CALENDAR_ID,
                timeMin=time_min,
                timeMax=time_max,
                singleEvents=True,
                orderBy="startTime",
            )
            .execute()
        )
