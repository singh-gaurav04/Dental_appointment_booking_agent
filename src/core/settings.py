from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

#===========environment variables===========
class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )
    #===========mistral ai credentials===========
    mistral_api_key: str = Field(..., description="Mistral AI API key")

    #===========google calendar credentials===========
    GOOGLE_CALENDAR_ID: str = Field(..., description="Google Calendar ID")
    GOOGLE_SERVICE_ACCOUNT_FILE: str
    TIMEZONE: str = "Asia/Kolkata"

    #===========twilio credentials===========
    TWILIO_ACCOUNT_SID: str = Field(..., description="Twilio Account SID")
    TWILIO_AUTH_TOKEN: str = Field(..., description="Twilio Auth Token")
    TWILIO_PHONE_NUMBER: str = Field(..., description="Twilio Phone Number")


#===========cache settings===========
@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
