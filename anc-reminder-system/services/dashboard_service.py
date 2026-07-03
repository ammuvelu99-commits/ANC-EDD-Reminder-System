from collections import defaultdict
from datetime import date
from typing import Iterable

from app.models import DashboardSummary, MotherRecord, ReminderCandidate
from config.settings import Settings, get_settings
from google_sheet.mapper import truthy
from services.history_service import ReminderHistoryService


class DashboardService:
    def __init__(self, history: ReminderHistoryService, settings: Settings | None = None):
        self.history = history
        self.settings = settings or get_settings()

    def build_summary(self, mothers: Iterable[MotherRecord], candidates: list[ReminderCandidate], today: date) -> DashboardSummary:
        mothers = list(mothers)
        total = len(mothers)
        edd_within = sum(1 for m in mothers if m.edd and 0 <= (m.edd - today).days <= self.settings.REMINDER_WINDOW_DAYS)
        high_risk = sum(1 for m in mothers if truthy(m.high_risk) or "high" in str(m.risk_category).lower() or "hrp" in str(m.risk_category).lower())
        heart = sum(1 for m in mothers if truthy(m.heart_disease) or "heart" in str(m.risk_category).lower())
        sent_today = self.history.sent_count_on(today)
        pending = max(0, len(candidates) - sent_today)

        phc_map: dict[str, dict] = defaultdict(lambda: {"phc": "", "total": 0, "edd_within_10_days": 0, "high_risk": 0, "heart_disease": 0})
        for m in mothers:
            key = m.phc or m.source_sheet or "Unknown"
            item = phc_map[key]
            item["phc"] = key
            item["total"] += 1
            if m.edd and 0 <= (m.edd - today).days <= self.settings.REMINDER_WINDOW_DAYS:
                item["edd_within_10_days"] += 1
            if truthy(m.high_risk) or "high" in str(m.risk_category).lower() or "hrp" in str(m.risk_category).lower():
                item["high_risk"] += 1
            if truthy(m.heart_disease) or "heart" in str(m.risk_category).lower():
                item["heart_disease"] += 1

        return DashboardSummary(
            total_mothers=total,
            edd_within_10_days=edd_within,
            high_risk_mothers=high_risk,
            heart_disease_mothers=heart,
            reminder_sent_today=sent_today,
            pending_reminders=len(candidates),
            phc_summary=list(phc_map.values()),
        )
