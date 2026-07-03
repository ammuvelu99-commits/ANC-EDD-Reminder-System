from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from .env/environment variables."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    APP_NAME: str = "ANC EDD Reminder System"
    ENVIRONMENT: str = "development"
    TIMEZONE: str = "Asia/Kolkata"

    # Google Sheet
    GOOGLE_SPREADSHEET_ID: str = ""
    GOOGLE_SERVICE_ACCOUNT_FILE: str = "credentials/google-service-account.json"
    GOOGLE_SHEET_RANGE: str = "A:Z"
    GOOGLE_WORKSHEETS: str = "Athani PHC,C.T. Palayam PHC,Ennamangalam PHC,Bargur PHC,Osur PHC"

    # Local fallback / demo mode
    SAMPLE_DATA_FILE: str = "data/sample_anc_mothers.csv"
    DEMO_TODAY: str = ""  # optional yyyy-mm-dd for testing

    # Database
    DATABASE_FILE: str = "anc_reminders.db"

    # Reminder rules
    REMINDER_WINDOW_DAYS: int = 10
    REMINDER_MATCH_MODE: str = "exact"  # exact or within
    HRP_REPEAT_INTERVAL_DAYS: int = 10
    HEART_REPEAT_INTERVAL_DAYS: int = 10
    SKIP_STATUSES: str = "delivered,delivery completed,completed,closed"

    # Scheduler
    ENABLE_SCHEDULER: bool = False
    SCHEDULE_TIME: str = "08:00"  # HH:MM, 24-hour format

    # WhatsApp
    WHATSAPP_PROVIDER: str = "dry_run"  # dry_run, cloud_api, twilio
    WHATSAPP_TARGET_MODE: str = "vhn"  # vhn, medical_officer, block_office, broadcast
    DEFAULT_RECIPIENTS: str = ""  # comma-separated E.164 numbers, example +919876543210
    MEDICAL_OFFICER_WHATSAPP: str = ""
    BLOCK_OFFICE_WHATSAPP: str = ""

    # Meta WhatsApp Cloud API
    WHATSAPP_CLOUD_API_VERSION: str = "v23.0"
    WHATSAPP_CLOUD_PHONE_NUMBER_ID: str = ""
    WHATSAPP_CLOUD_ACCESS_TOKEN: str = ""
    WHATSAPP_CLOUD_USE_TEMPLATE: bool = False
    WHATSAPP_CLOUD_TEMPLATE_NAME: str = "anc_delivery_reminder"
    WHATSAPP_CLOUD_TEMPLATE_LANG: str = "en_US"

    # Twilio WhatsApp API
    TWILIO_ACCOUNT_SID: str = ""
    TWILIO_AUTH_TOKEN: str = ""
    TWILIO_WHATSAPP_FROM: str = "whatsapp:+14155238886"
    TWILIO_USE_CONTENT_TEMPLATE: bool = False
    TWILIO_CONTENT_SID: str = ""

    # Reports
    REPORTS_DIR: str = "reports/generated"
    LOGS_DIR: str = "logs"

    @property
    def worksheets(self) -> List[str]:
        return [x.strip() for x in self.GOOGLE_WORKSHEETS.split(",") if x.strip()]

    @property
    def default_recipients(self) -> List[str]:
        return [x.strip() for x in self.DEFAULT_RECIPIENTS.split(",") if x.strip()]

    @property
    def skip_statuses(self) -> set[str]:
        return {x.strip().lower() for x in self.SKIP_STATUSES.split(",") if x.strip()}

    @property
    def reports_path(self) -> Path:
        p = Path(self.REPORTS_DIR)
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def logs_path(self) -> Path:
        p = Path(self.LOGS_DIR)
        p.mkdir(parents=True, exist_ok=True)
        return p


@lru_cache
def get_settings() -> Settings:
    return Settings()
