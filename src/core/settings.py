from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


def resolve_project_path(path: str) -> Path:
    file_path = Path(path)
    if file_path.is_absolute():
        return file_path
    return PROJECT_ROOT / file_path


#===========environment variables===========
class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    #===========google calendar credentials===========
    GOOGLE_CALENDAR_ID: str = Field(..., description="Google Calendar ID")
    GOOGLE_SERVICE_ACCOUNT_FILE: str
    TIMEZONE: str = "Asia/Kolkata"

    #===========twilio credentials===========
    TWILIO_ACCOUNT_SID: str = Field(..., description="Twilio Account SID")
    TWILIO_AUTH_TOKEN: str = Field(..., description="Twilio Auth Token")
    TWILIO_PHONE_NUMBER: str = Field(..., description="Twilio Phone Number")

    #===========firebase credentials===========
    FIREBASE_PROJECT_ID: str = Field(..., description="Firebase project ID")
    FIREBASE_SERVICE_ACCOUNT_FILE: str = Field(
        default="credentials/google-service-account.json",
        description="Firebase service account JSON path",
    )
    USE_IN_MEMORY_STORE: bool = Field(
        default=False,
        description="Use in-memory storage instead of Firestore for local testing",
    )

    #===========admin api===========
    ADMIN_API_KEY: str = Field(default="change-me", description="Admin API key")

    #===========app url===========
    BASE_URL: str = Field(
        default="http://127.0.0.1:8080",
        description="Public base URL of this API (used for VAPI Server URL and local tests)",
    )

    @property
    def vapi_webhook_url(self) -> str:
        return f"{self.BASE_URL.rstrip('/')}/api/v1/vapi/webhook"


#===========cache settings===========
@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
