from google.oauth2 import service_account
from googleapiclient.discovery import build
from rich import print

SCOPES = ["https://www.googleapis.com/auth/calendar"]

credentials = service_account.Credentials.from_service_account_file(
    "credentials/google-service-account.json",
    scopes=SCOPES,
)

service = build("calendar", "v3", credentials=credentials)

calendar = service.calendars().get(
    calendarId="gaurav26lnct@gmail.com"
).execute()

print(calendar)