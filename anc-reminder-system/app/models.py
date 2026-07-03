from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field


class MotherRecord(BaseModel):
    district: str = ""
    block: str = ""
    phc: str = ""
    village: str = ""
    mother_name: str = ""
    husband_name: str = ""
    phone_number: str = ""
    rch_id: str = ""
    edd: Optional[date] = None
    risk_category: str = ""
    high_risk: str = ""
    heart_disease: str = ""
    vhn_name: str = ""
    vhn_mobile_number: str = ""
    status: str = ""
    remarks: str = ""
    reminder_sent: str = ""
    reminder_date: str = ""
    source_sheet: str = ""


class ReminderCandidate(BaseModel):
    mother: MotherRecord
    rule_type: str = Field(description="EDD_10_DAYS, HRP_REPEAT, HEART_DISEASE_REPEAT")
    risk_type: str
    days_remaining: int
    reminder_date: date
    message: str = ""
    recipients: list[str] = []


class SendResult(BaseModel):
    recipient: str
    provider: str
    success: bool
    status: str
    external_id: str = ""
    error: str = ""
    sent_at: datetime = Field(default_factory=datetime.now)


class DashboardSummary(BaseModel):
    total_mothers: int
    edd_within_10_days: int
    high_risk_mothers: int
    heart_disease_mothers: int
    reminder_sent_today: int
    pending_reminders: int
    phc_summary: list[dict]
